from collections import Counter
from collections.abc import Mapping

from django import template
from django.core.exceptions import ImproperlyConfigured
from django.templatetags.static import static
from django.utils.html import format_html_join

from pattern_library import get_setting

register = template.Library()


@register.simple_tag
def pattern_library_custom_css():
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
    return format_html_join(
        "\n", '<link rel="stylesheet" href="{}">', ((static(path),) for path in paths)
    )


@register.simple_tag
def pattern_library_site_title():
    return get_setting("SITE_TITLE")


@register.simple_tag
def ambiguous_singleton_folders(groups):
    names = {
        folder: str(group["templates_stored"][0].pattern_name).casefold()
        for folder, group in groups.items()
        if not group["template_groups"] and len(group["templates_stored"]) == 1
    }
    counts = Counter(names.values())
    return {folder for folder, name in names.items() if counts[name] > 1}


@register.simple_tag
def pattern_library_viewports():
    viewports = get_setting("VIEWPORTS")
    if not isinstance(viewports, Mapping):
        raise ImproperlyConfigured(
            "PATTERN_LIBRARY['VIEWPORTS'] must be a mapping of labels to viewport definitions."
        )
    for label, preset in viewports.items():
        if (
            not isinstance(label, str)
            or not label.strip()
            or label.strip().casefold() == "full"
        ):
            raise ImproperlyConfigured(
                "Each VIEWPORTS label must be non-empty. The label 'Full' is reserved."
            )
        width = preset.get("width") if isinstance(preset, Mapping) else None
        if not isinstance(width, int) or isinstance(width, bool) or width <= 0:
            raise ImproperlyConfigured(
                f"The VIEWPORTS width for {label!r} must be a positive integer in pixels."
            )
    return viewports.items()
