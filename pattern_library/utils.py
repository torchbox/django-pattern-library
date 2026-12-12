from __future__ import annotations

import operator
import os
import re
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol, TypedDict, TypeVar, cast

from django.http import HttpRequest
from django.template import TemplateDoesNotExist, engines
from django.template.context import Context
from django.template.loader import get_template, render_to_string
from django.template.loader_tags import ExtendsNode
from django.utils.html import escape
from django.utils.safestring import mark_safe

import markdown
import yaml

from pattern_library import (
    get_pattern_context_var_name,
    get_pattern_template_suffix,
    get_sections,
)
from pattern_library.context_modifiers import registry
from pattern_library.exceptions import TemplateIsNotPattern
from pattern_library.jinja2 import render_with_ancestors
from pattern_library.yaml import PatternLibraryLoader

if TYPE_CHECKING:
    from django.template.backends.django import Template as DjangoTemplate
    from django.template.backends.jinja2 import Template as JinjaTemplate


class _PatternOrigin(Protocol):
    template_name: str


class PatternEntry(Protocol):
    """Navigation metadata attached to compiled templates during discovery."""

    origin: _PatternOrigin
    pattern_name: str
    pattern_filename: str
    pattern_status: str


_Value = TypeVar("_Value")
INCLUDED_TAG_OVERRIDES = "__pattern_library_included_tag_overrides"


class PatternGroup(TypedDict):
    """Patterns and child groups in sidebar order."""

    templates_stored: list[PatternEntry]
    template_groups: dict[str, PatternGroup]


def path_to_section() -> dict[str, str]:
    """Map each configured folder prefix to its navigation section."""
    section_config = get_sections()
    sections = {}
    for section, paths in section_config:
        for path in paths:
            sections[path] = section
    return sections


def is_pattern(template_name: str) -> bool:
    """Check whether the template has a pattern suffix and belongs to a section."""
    if not template_name.endswith(get_pattern_template_suffix()):
        return False

    section, _path = section_for(os.path.dirname(template_name))  # noqa: PTH120 - keep the empty prefix for bare filenames
    return section is not None


def is_pattern_library_context(context: Context | Mapping[str, object]) -> bool:
    """Return whether this context is being rendered by the pattern library."""
    context_var_name = get_pattern_context_var_name()

    return context.get(context_var_name) is True


def section_for(template_folder: str) -> tuple[str | None, str | None]:
    """Return the section name and configured prefix for a template folder."""
    paths = path_to_section()
    for path in paths:
        if template_folder.startswith(path):
            return paths[path], path
    return None, None


def base_dict() -> PatternGroup:
    """Create an empty navigation group."""
    return {"templates_stored": [], "template_groups": {}}


def order_dict(
    dictionary: Mapping[str, _Value], key_sort: Callable[[str], int] | None = None
) -> dict[str, _Value]:
    """Return a dictionary ordered by key or by the supplied section ranking."""
    # Order a dictionary by the keys
    values = list(dictionary.items())
    if not key_sort:
        values.sort(key=operator.itemgetter(0))
    else:
        values.sort(key=lambda key: key_sort(key[0]))
    return dict(values)


def sort_pattern_entries(group: PatternGroup) -> None:
    """Order patterns by display name and filename at every navigation level."""
    group["templates_stored"].sort(
        key=lambda template: (
            str(template.pattern_name).casefold(),
            template.pattern_filename,
        )
    )
    for subgroup in group["template_groups"].values():
        sort_pattern_entries(subgroup)


def get_template_dirs() -> list[Path]:
    """Collect template roots in backend resolution order without duplicates."""
    template_dirs = []
    for engine in engines.all():
        template_dirs.extend(engine.template_dirs)

    # Normalize paths and preserve engine resolution order while de-duplicating.
    return list(dict.fromkeys(Path(d).absolute() for d in template_dirs))


def get_pattern_config_str(template_name: str) -> str:
    """Read the YAML sidecar, preferring .yaml over .yml."""
    replace_pattern = f"{get_pattern_template_suffix()}$"
    context_path = re.sub(replace_pattern, "", template_name)

    context_name = context_path + ".yaml"
    try:
        context_file = get_template(context_name)
    except TemplateDoesNotExist:
        context_name = context_path + ".yml"
        try:
            context_file = get_template(context_name)
        except TemplateDoesNotExist:
            return ""

    return cast(str, context_file.render())


def get_pattern_config(template_name: str) -> dict[str, Any]:
    """Load template metadata and context with the project's registered YAML tags."""
    registry.search_for_modifiers()
    config_str = get_pattern_config_str(template_name)
    if config_str:
        # Project-owned YAML supports registered constructors on our FullLoader.
        return cast(dict[str, Any], yaml.load(config_str, Loader=PatternLibraryLoader))  # noqa: S506 - project-defined constructors
    return {}


def get_pattern_status(config: dict[str, object]) -> str:
    """Return a trimmed status label when the sidecar defines a string."""
    status = config.get("status")
    return status.strip() if isinstance(status, str) else ""


def mark_context_strings_safe(
    value: object,
    parent: list[Any] | dict[Any, Any] | None = None,
    subscript: object = None,
) -> None:
    """Mark strings from trusted pattern configuration as HTML in place."""
    if isinstance(value, list):
        for index, sub_value in enumerate(value):
            mark_context_strings_safe(sub_value, parent=value, subscript=index)

    elif isinstance(value, dict):
        for key, sub_value in value.items():
            mark_context_strings_safe(sub_value, parent=value, subscript=key)

    elif isinstance(value, str):
        if parent is None:
            raise TypeError(
                "A string context value must belong to a list or dictionary"
            )
        html = mark_safe(value)  # noqa: S308 - trusted project fixture HTML
        if isinstance(parent, list):
            parent[cast(int, subscript)] = html
        else:
            parent[subscript] = html


def get_pattern_context(
    template_name: str, *, for_include: bool = False
) -> dict[str, Any]:
    """Build the preview context, including local tag overrides for an include."""
    config = get_pattern_config(template_name)
    context = config.get("context", {})

    mark_context_strings_safe(context)
    if for_include:
        context[get_pattern_context_var_name()] = True
        context[INCLUDED_TAG_OVERRIDES] = (template_name, config.get("tags") or {})

    return context


def get_pattern_markdown(template_name: str) -> str:
    """Render the Markdown sidecar for the pattern documentation tab."""
    replace_pattern = f"{get_pattern_template_suffix()}$"
    md_path = re.sub(replace_pattern, "", template_name)

    md_name = md_path + ".md"
    try:
        md_file = get_template(md_name)
    except TemplateDoesNotExist:
        return ""

    return markdown.markdown(Path(md_file.origin.name).read_text(encoding="utf-8"))


def render_pattern(
    request: HttpRequest | None,
    template_name: str,
    allow_non_patterns: bool = False,
    config: dict[str, Any] | None = None,
    *,
    ancestors: list[str] | None = None,
) -> str:
    """Render a pattern with its preview context and optionally record its ancestry."""
    if not allow_non_patterns and not is_pattern(template_name):
        raise TemplateIsNotPattern

    if not config:
        config = get_pattern_config(template_name)

    context = config.get("context", {})
    tags = config.get("tags") or {}
    mark_context_strings_safe(context)
    context[get_pattern_context_var_name()] = True
    context["__pattern_library_tag_overrides"] = tags
    for modifier in registry.get_for_template(template_name):
        modifier(context=context, request=request)
    if ancestors is not None:
        template = get_template(template_name)
        if TemplateRenderer._get_engine(template) is JinjaTemplateRenderer:
            return render_with_ancestors(
                template, template_name, context, request, ancestors
            )
        ancestors.extend(
            DTLTemplateRenderer.get_template_ancestors(template_name, context)
        )
        return cast(str, template.render(context, request))
    return cast(str, render_to_string(template_name, request=request, context=context))


def get_renderer() -> type[TemplateRenderer]:
    """Return the renderer shared by the library and the export command."""
    return TemplateRenderer


def _templates_in_folder(
    root: str | Path,
    files: Sequence[str],
    lookup_dir: Path,
    base_path: str,
    on_error: Callable[[str, Exception], None] | None,
) -> list[PatternEntry]:
    found_templates = []
    for current_file in files:
        pattern_path = os.path.relpath(Path(root) / current_file, lookup_dir)

        if is_pattern(pattern_path):
            try:
                template = cast(PatternEntry, get_template(pattern_path))
                pattern_config = get_pattern_config(pattern_path)
                pattern_name = pattern_config.get("name")
            except Exception as error:
                if on_error is None:
                    raise
                on_error(pattern_path, error)
                continue
            pattern_filename = os.path.relpath(
                template.origin.template_name,
                base_path,
            )
            if pattern_name:
                template.pattern_name = pattern_name
            else:
                template.pattern_name = pattern_filename

            template.pattern_status = get_pattern_status(pattern_config)
            template.pattern_filename = pattern_filename

            found_templates.append(template)

    return found_templates


class TemplateRenderer:
    """Discover patterns and dispatch source and inheritance lookups to their backend."""

    @classmethod
    def get_pattern_templates(
        cls, *, on_error: Callable[[str, Exception], None] | None = None
    ) -> PatternGroup:
        """Discover templates in sidebar order, optionally reporting per-pattern failures."""
        templates = base_dict()
        template_dirs = get_template_dirs()

        for lookup_dir in template_dirs:
            for root, _dirs, files in os.walk(lookup_dir, topdown=True):
                # Ignore folders without files
                if not files:
                    continue

                base_path = os.path.relpath(root, lookup_dir)
                section, path = section_for(base_path)

                # It has no section, ignore it
                if not section or path is None:
                    continue

                found_templates = _templates_in_folder(
                    root, files, lookup_dir, base_path, on_error
                )
                if found_templates:
                    sub_folders = os.path.relpath(base_path, path)
                    templates_to_store = templates
                    for folder in [section, *(Path(sub_folders).parts or (".",))]:
                        templates_to_store = templates_to_store[
                            "template_groups"
                        ].setdefault(folder, base_dict())

                    templates_to_store["templates_stored"].extend(found_templates)

        sort_pattern_entries(templates)

        # Order the immediate groups within each section alphabetically
        for templates_objs in templates["template_groups"].values():
            templates_objs["template_groups"] = order_dict(
                templates_objs["template_groups"]
            )

        # Order the top level by the sections
        section_order = [section for section, _ in get_sections()]
        templates["template_groups"] = order_dict(
            templates["template_groups"], key_sort=lambda key: section_order.index(key)
        )

        return templates

    @classmethod
    def get_pattern_source(cls, template: DjangoTemplate | JinjaTemplate) -> str:
        """Return escaped source for the template information panel."""
        return cls._get_engine(template).get_pattern_source(template)

    @classmethod
    def get_template_ancestors(
        cls, template_name: str, context: Context | dict[str, Any] | None = None
    ) -> list[str]:
        """Find the inheritance chain used to decide whether to wrap a preview."""
        template = get_template(template_name)
        return cls._get_engine(template).get_template_ancestors(
            template_name, context=context
        )

    @classmethod
    def _get_engine(
        cls, template: DjangoTemplate | JinjaTemplate
    ) -> type[DTLTemplateRenderer] | type[JinjaTemplateRenderer]:
        if "jinja" in str(type(template)).lower():
            return JinjaTemplateRenderer
        return DTLTemplateRenderer


class DTLTemplateRenderer:
    """Read source and resolve parent templates with Django Templates."""

    @staticmethod
    def get_pattern_source(template: DjangoTemplate | JinjaTemplate) -> str:
        """Return escaped source for the template information panel."""
        return cast(str, escape(template.template.source))

    @classmethod
    def get_template_ancestors(
        cls,
        template_name: str,
        context: Context | dict[str, Any] | None = None,
        ancestors: list[str] | None = None,
    ) -> list[str]:
        """
        Returns a list of template names, starting with provided name
        and followed by the names of any templates that extends until
        the most extended template is reached.
        """
        if ancestors is None:
            ancestors = [template_name]

        if context is None:
            context = Context()

        pattern_template = get_template(template_name)

        for node in pattern_template.template.nodelist:
            if isinstance(node, ExtendsNode):
                parent_template_name = node.parent_name.resolve(context)
                ancestors.append(parent_template_name)
                cls.get_template_ancestors(
                    parent_template_name, context=context, ancestors=ancestors
                )
                break

        return ancestors


class JinjaTemplateRenderer:
    """Read Jinja source files and trace inheritance during rendering."""

    @staticmethod
    def get_pattern_source(template: DjangoTemplate | JinjaTemplate) -> str:
        """Return escaped source for the template information panel."""
        return cast(
            str, escape(Path(template.template.filename).read_text(encoding="utf-8"))
        )

    @classmethod
    def get_template_ancestors(
        cls,
        template_name: str,
        context: Context | dict[str, Any] | None = None,
        ancestors: list[str] | None = None,
    ) -> list[str]:
        """Find the inheritance chain used to decide whether to wrap a preview."""
        if ancestors is None:
            ancestors = []
        if context is None:
            context = get_pattern_context(template_name)
        elif isinstance(context, Context):
            context = context.flatten()
        render_with_ancestors(
            get_template(template_name), template_name, context, None, ancestors
        )
        return ancestors
