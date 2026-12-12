from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, cast

from django.template import Context, ContextPopException, Library, TemplateSyntaxError
from django.template.base import (
    Parser,
    Token,
    token_kwargs,
)
from django.template.loader_tags import ExtendsNode as DjangoExtendsNode
from django.template.loader_tags import IncludeNode as DjangoIncludeNode
from django.template.loader_tags import construct_relative_path

from pattern_library.utils import get_pattern_context, is_pattern_library_context

if TYPE_CHECKING:
    from jinja2 import Template as JinjaTemplate
    from jinja2.compiler import CodeGenerator, Frame
    from jinja2.nodes import Extends
    from jinja2.runtime import Context as JinjaContext


register = Library()


class ExtendsNode(DjangoExtendsNode):
    """A copy of Django's ExtendsNode that injects context from a file."""

    def render(self, context: Context) -> str:
        """Render the child with parent defaults below its explicit context."""
        if is_pattern_library_context(context):
            parent_name = self.parent_name.resolve(context)
            parent_context = get_pattern_context(parent_name)
            if parent_context:
                # We want parent_context to appear later in the lookup process
                # than context of the actual template.
                # So we push parent_context into the beginning of the context stack.
                # See https://docs.djangoproject.com/en/1.11/ref/templates/api/#playing-with-context-objects
                pop_dicts = []
                try:
                    while True:
                        pop_dicts.append(context.pop())
                except ContextPopException:
                    pass

                context.push(parent_context)

                for pop_dict in reversed(pop_dicts):
                    context.push(pop_dict)

        return cast(str, super().render(context))


def merge_pattern_context(context: Context, pattern_context: dict[str, Any]) -> None:
    """Fill missing include values and preserve explicit arguments."""
    # Looping over keys in pattern_context:
    #  - If a key is present in context and both values are dicts,
    #    update the pattern_context value with the context value
    for key, value in pattern_context.items():
        if key in context:
            parent_value = context[key]
            if isinstance(parent_value, dict) and isinstance(value, dict):
                value.update(parent_value)
            # TODO: Recursion? Apply similar logic to parent_value and value


class IncludeNode(DjangoIncludeNode):
    """A copy of Django's IncludeNode that injects context from a file."""

    def render(self, context: Context) -> str:
        """Render the include with the defaults and overrides for its pattern."""
        if is_pattern_library_context(context):
            template = self.template.resolve(context)
            pattern_context = get_pattern_context(template, for_include=True)
            extra_context = {
                name: var.resolve(context) for name, var in self.extra_context.items()
            }

            if self.isolated_context:
                context = cast(Context, context.new())

            merge_pattern_context(context, pattern_context)

            with context.push(pattern_context), context.push(extra_context):
                original_extra_context = self.extra_context
                original_isolated_context = self.isolated_context

                # Force superclass to render with the exact context we've provided.
                self.extra_context = {}
                self.isolated_context = False
                output = cast(str, super().render(context))

                # Restore original context variables (nodes are rendered repeatedly inside for loops etc.)
                self.extra_context = original_extra_context
                self.isolated_context = original_isolated_context

                return output

        return cast(str, super().render(context))


@register.tag("extends")
def do_extends(parser: Parser, token: Token) -> ExtendsNode:
    """
    A copy of Django's built-in {% extends ... %} tag that uses our custom
    ExtendsNode to allow us to load dummy context for the pattern library.
    """
    bits = token.split_contents()
    if len(bits) != 2:
        raise TemplateSyntaxError(f"'{bits[0]}' takes one argument")
    bits[1] = construct_relative_path(
        getattr(parser.origin, "template_name", None), bits[1]
    )
    parent_name = parser.compile_filter(bits[1])
    nodelist = parser.parse()
    if nodelist.get_nodes_by_type(ExtendsNode):
        raise TemplateSyntaxError(
            f"'{bits[0]}' cannot appear more than once in the same template"
        )
    return ExtendsNode(nodelist, parent_name)


@register.tag("include")
def do_include(parser: Parser, token: Token) -> IncludeNode:
    """
    A copy of Django's built-in {% include ... %} tag that uses our custom
    IncludeNode to allow us to load dummy context for the pattern library.
    """
    bits = token.split_contents()
    if len(bits) < 2:
        raise TemplateSyntaxError(
            f"{bits[0]!r} tag takes at least one argument: the name of the template to "
            "be included."
        )
    options = {}
    remaining_bits = bits[2:]
    while remaining_bits:
        option = remaining_bits.pop(0)
        if option in options:
            raise TemplateSyntaxError(
                f"The {option!r} option was specified more than once."
            )
        if option == "with":
            value = token_kwargs(remaining_bits, parser, support_legacy=False)
            if not value:
                raise TemplateSyntaxError(
                    f'"with" in {bits[0]!r} tag needs at least one keyword argument.'
                )
        elif option == "only":
            value = True
        else:
            raise TemplateSyntaxError(
                f"Unknown argument for {bits[0]!r} tag: {option!r}."
            )
        options[option] = value
    isolated_context = options.get("only", False)
    namemap = options.get("with", {})
    bits[1] = construct_relative_path(
        getattr(parser.origin, "template_name", None), bits[1]
    )
    return IncludeNode(
        parser.compile_filter(bits[1]),
        extra_context=namemap,
        isolated_context=isolated_context,
    )


def visit_extends(self: CodeGenerator, node: Extends, frame: Frame) -> None:
    """Compile the parent template with its pattern context.

    Is called as part of the compiler CodeGenerator
    and adds a line to use the template_new_context as
    part of the runtime render to pull in the dpl context
    Handles visiting extends
    """
    from .monkey_utils import jinja_visit_Extends

    # override_jinja_tags saves the original method before installing this hook.
    if jinja_visit_Extends is None:
        raise RuntimeError(
            "Install the pattern library Jinja hooks before compiling templates"
        )
    jinja_visit_Extends(self, node, frame)
    # addition to update the context with dpl context
    # calls the template_new_context method below when
    # invoked at runtime
    self.writeline(
        "parent_template.new_context(context.get_all(), True,"
        f" {self.dump_local_context(frame)})"
    )


def template_new_context(
    self: JinjaTemplate,
    vars: dict[str, Any] | None = None,
    shared: bool = False,
    locals: Mapping[str, Any] | None = None,
) -> JinjaContext:
    """Include the named pattern's YAML defaults in its Jinja context.

    Is called as part of Template.render by jinja2 and is updated
    to pull in the dpl context
    Create a new :class:`Context` for this template.  The vars
    provided will be passed to the template.  Per default the globals
    are added to the context.  If shared is set to `True` the data
    is passed as is to the context without adding the globals.

    `locals` can be a dict of local variables for internal usage.
    """
    from jinja2.runtime import new_context

    if (
        vars is not None
        and self.name is not None
        and is_pattern_library_context(vars)
        and (pattern_context := get_pattern_context(self.name))
    ):
        for k, v in pattern_context.items():
            vars.setdefault(k, v)

    return new_context(
        self.environment, self.name, self.blocks, vars, shared, self.globals, locals
    )
