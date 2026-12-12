from collections import Counter
from typing import cast

from django import template
from django.core.exceptions import ImproperlyConfigured
from django.templatetags.static import static
from django.utils.html import format_html_join

from pattern_library import get_setting
from pattern_library.utils import PatternGroup

register = template.Library()


@register.simple_tag
def pattern_library_custom_css() -> str:
    """Load project stylesheets after the library bundle."""
    paths = get_setting("CUSTOM_CSS")
    if paths is None:
        return ""
    if isinstance(paths, str):
        paths = [paths] if paths else []
    if not isinstance(paths, (list, tuple)) or not all(
        isinstance(path, str) and path for path in paths
    ):
        raise ImproperlyConfigured(
            "PATTERN_LIBRARY['CUSTOM_CSS'] must be a static file path "
            "or a list or tuple of static file paths."
        )
    return cast(
        str,
        format_html_join(
            "\n",
            '<link rel="stylesheet" href="{}">',
            ((static(path),) for path in paths),
        ),
    )


@register.simple_tag
def pattern_library_site_title() -> str:
    """Return the configured library title."""
    return get_setting("SITE_TITLE")


@register.simple_tag
def ambiguous_singleton_folders(groups: dict[str, PatternGroup]) -> set[str]:
    """Keep folder names when hiding them would create ambiguous links."""
    names = {
        folder: str(group["templates_stored"][0].pattern_name).casefold()
        for folder, group in groups.items()
        if not group["template_groups"] and len(group["templates_stored"]) == 1
    }
    counts = Counter(names.values())
    return {folder for folder, name in names.items() if counts[name] > 1}
