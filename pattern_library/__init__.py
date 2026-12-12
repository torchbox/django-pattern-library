from collections.abc import Sequence
from typing import Literal, TypedDict, overload

from .context_modifiers import register_context_modifier

__all__ = [
    "DEFAULT_SETTINGS",
    "PatternLibrarySettings",
    "get_base_template_names",
    "get_pattern_base_template_name",
    "get_pattern_context_var_name",
    "get_pattern_template_suffix",
    "get_sections",
    "get_setting",
    "register_context_modifier",
]

Sections = Sequence[tuple[str, Sequence[str]]]


class PatternLibrarySettings(TypedDict, total=False):
    """Project overrides for Django's PATTERN_LIBRARY setting."""

    PATTERN_BASE_TEMPLATE_NAME: str
    BASE_TEMPLATE_NAMES: Sequence[str]
    TEMPLATE_SUFFIX: str
    SECTIONS: Sections
    CUSTOM_CSS: str | list[str] | tuple[str, ...] | None
    SITE_TITLE: str


DEFAULT_SETTINGS: PatternLibrarySettings = {
    # PATTERN_BASE_TEMPLATE_NAME is the template that fragments will be wrapped with.
    # It should include any required CSS and JS and output
    # `pattern_library_rendered_pattern` from context.
    "PATTERN_BASE_TEMPLATE_NAME": "patterns/base.html",
    # Any template in BASE_TEMPLATE_NAMES or any template that extends a template in
    # BASE_TEMPLATE_NAMES is a "page" and will be rendered as-is without being wrapped.
    "BASE_TEMPLATE_NAMES": ["patterns/base_page.html"],
    "TEMPLATE_SUFFIX": ".html",
    # SECTIONS controls the groups of templates that appear in the navigation. The keys
    # are the group titles and the value are lists of template name prefixes that will
    # be searched to populate the groups.
    "SECTIONS": (
        ("atoms", ["patterns/atoms"]),
        ("molecules", ["patterns/molecules"]),
        ("organisms", ["patterns/organisms"]),
        ("templates", ["patterns/templates"]),
        ("pages", ["patterns/pages"]),
    ),
    "CUSTOM_CSS": None,
    "SITE_TITLE": "Django Pattern Library",
}


@overload
def get_setting(
    attr: Literal["PATTERN_BASE_TEMPLATE_NAME", "TEMPLATE_SUFFIX", "SITE_TITLE"],
) -> str: ...
@overload
def get_setting(attr: Literal["BASE_TEMPLATE_NAMES"]) -> Sequence[str]: ...
@overload
def get_setting(attr: Literal["SECTIONS"]) -> Sections: ...
@overload
def get_setting(
    attr: Literal["CUSTOM_CSS"],
) -> str | list[str] | tuple[str, ...] | None: ...
@overload
def get_setting(attr: str) -> object: ...


def get_setting(attr: str) -> object:
    """Look up a project override, falling back to the library defaults."""
    from django.conf import settings

    library_settings: dict[str, object] = {**DEFAULT_SETTINGS}
    library_settings.update(getattr(settings, "PATTERN_LIBRARY", {}))
    return library_settings.get(attr)


def get_pattern_template_suffix() -> str:
    """Return the file suffix used for pattern discovery."""
    return get_setting("TEMPLATE_SUFFIX")


def get_pattern_base_template_name() -> str:
    """Return the template that wraps standalone fragments."""
    return get_setting("PATTERN_BASE_TEMPLATE_NAME")


def get_base_template_names() -> Sequence[str]:
    """Return the page ancestors that prevent double wrapping."""
    return get_setting("BASE_TEMPLATE_NAMES")


def get_sections() -> Sections:
    """Return the ordered sidebar sections and their template prefixes."""
    return get_setting("SECTIONS")


def get_pattern_context_var_name() -> str:
    """Return the context key marking a pattern-library render."""
    return "is_pattern_library"
