import inspect
import logging
from collections.abc import Callable
from typing import cast

from django.template.base import Node, Parser, Token
from django.template.library import Library, SimpleNode

from pattern_library.utils import (
    INCLUDED_TAG_OVERRIDES,
    is_pattern_library_context,
    render_pattern,
)

logger = logging.getLogger(__name__)
UNSPECIFIED = object()


def _get_tag_config(context, origin, tag_name, arguments):
    overrides = context.get("__pattern_library_tag_overrides", {}).get(tag_name) or {}
    if arguments in overrides:
        return overrides[arguments]

    # An included template's defaults apply only to tags in that template.
    included_name, included_tags = context.get(INCLUDED_TAG_OVERRIDES, (None, {}))
    if included_name == getattr(origin, "template_name", None):
        return (included_tags.get(tag_name) or {}).get(arguments)
    return None


def _render_tag_override(tag_config, node, context):
    if tag_config and "raw" in tag_config:
        result = tag_config["raw"]
    elif tag_config and "template_name" in tag_config:
        result = render_pattern(
            context.get("request"), tag_config["template_name"], allow_non_patterns=True
        )
    else:
        return UNSPECIFIED

    target_var = (
        node.target_var
        if isinstance(node, SimpleNode)
        else tag_config.get("target_var")
    )
    if target_var:
        context[target_var] = result
        return ""
    return str(result)


def override_tag(
    register: Library,
    name: str,
    default_html: object = UNSPECIFIED,
) -> Callable[[Parser, Token], Node]:
    """Override a registered template tag when rendering pattern-library templates."""
    original_tag = register.tags[name]

    def tag_func(parser: Parser, token: Token) -> Node:
        original_node = cast(Node, original_tag(parser, token))
        original_node_render = original_node.render

        def node_render(context):
            if not is_pattern_library_context(context):
                return original_node_render(context)

            tag_name, *bits = token.split_contents()
            tag_config = _get_tag_config(
                context, parser.origin, tag_name, " ".join(bits).strip()
            )
            result = _render_tag_override(tag_config, original_node, context)
            if result is not UNSPECIFIED:
                return result
            if default_html is not UNSPECIFIED:
                if not isinstance(default_html, str):
                    trace = inspect.stack()[1]
                    raise TypeError(
                        f'default_html argument to override_tag must be a string (line {trace.lineno} in "{trace.filename}")'
                    )
                return default_html

            logger.warning(
                'No default or stub data defined for the "%s" tag in the "%s" template',
                tag_name,
                getattr(parser.origin, "template_name", None),
            )
            return original_node_render(context)

        original_node.render = node_render

        return original_node

    register.tag(name, tag_func)
    return tag_func


# have to export the original jinja visit Extends
# in the case jinja tags are being overriden
jinja_visit_Extends: Callable | None = None


def override_jinja_tags() -> None:
    """
    Experimental. Overrides jinja extends and include tags for use in your pattern library.
    Call it in your settings to override tags
    """
    global jinja_visit_Extends
    try:
        from jinja2.compiler import CodeGenerator as JinjaCodeGenerator
        from jinja2.environment import Template as JinjaTemplate
    except ModuleNotFoundError as exc:
        if exc.name != "jinja2":
            raise
        raise ModuleNotFoundError(
            "install jinja2 to override jinja tags", name="jinja2"
        ) from exc

    from pattern_library.loader_tags import template_new_context, visit_extends

    jinja_visit_Extends = JinjaCodeGenerator.visit_Extends
    JinjaTemplate.new_context = template_new_context
    JinjaCodeGenerator.visit_Extends = visit_extends
