from collections.abc import Mapping

import django
from django.core.exceptions import ImproperlyConfigured

from .context_modifiers import register_context_modifier

if django.VERSION < (3, 2):
    default_app_config = "pattern_library.apps.PatternLibraryAppConfig"

__all__ = [
    "DEFAULT_SETTINGS",
    "get_setting",
    "get_pattern_template_suffix",
    "get_pattern_base_template_name",
    "get_base_template_names",
    "get_sections",
    "get_viewports",
    "get_pattern_context_var_name",
    "register_context_modifier",
]

DEFAULT_SETTINGS = {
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
    "VIEWPORTS": {"S": {"width": 320}, "M": {"width": 768}, "L": {"width": 1024}},
    "CUSTOM_CSS": None,
    "SITE_TITLE": "Django Pattern Library",
}


def get_setting(attr):
    from django.conf import settings

    library_settings = DEFAULT_SETTINGS.copy()
    library_settings.update(getattr(settings, "PATTERN_LIBRARY", {}))
    return library_settings.get(attr)


def get_pattern_template_suffix():
    return get_setting("TEMPLATE_SUFFIX")


def get_pattern_base_template_name():
    return get_setting("PATTERN_BASE_TEMPLATE_NAME")


def get_base_template_names():
    return get_setting("BASE_TEMPLATE_NAMES")


def get_sections():
    return get_setting("SECTIONS")


def get_pattern_context_var_name():
    return "is_pattern_library"


def get_viewports():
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
