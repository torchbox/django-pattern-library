import json
from xml.etree import ElementTree

from django.http import Http404, HttpResponse, JsonResponse
from django.template.loader import get_template
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.utils.html import escape
from django.utils.safestring import mark_safe
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_safe
from django.views.generic.base import TemplateView

from pattern_library import (
    get_base_template_names,
    get_pattern_base_template_name,
    get_viewports,
)
from pattern_library.exceptions import PatternLibraryEmpty, TemplateIsNotPattern
from pattern_library.utils import (
    get_pattern_config,
    get_pattern_config_str,
    get_pattern_markdown,
    get_pattern_status,
    get_renderer,
    get_sections,
    is_pattern,
    render_pattern,
)


class IndexView(TemplateView):
    http_method_names = ("get",)
    template_name = "pattern_library/index.html"

    def first_template_from_group(self, templates):
        try:
            return templates["templates_stored"][0]
        except IndexError:
            for template_group in templates["template_groups"].values():
                return self.first_template_from_group(template_group)
        return None

    def get_first_template(self, templates):
        first_template = self.first_template_from_group(templates)
        if first_template:
            return first_template.origin.template_name

        sections = get_sections()
        if sections:
            raise PatternLibraryEmpty(
                "No templates found matching: '%s'" % str(sections)
            )
        else:
            raise PatternLibraryEmpty(
                "No 'SECTIONS' found in the 'PATTERN_LIBRARY' setting"
            )

    def get(self, request, pattern_template_name=None):
        # Get all pattern templates
        renderer = get_renderer()
        templates = renderer.get_pattern_templates()

        if pattern_template_name is None:
            # Just display the first pattern if a specific one isn't requested
            pattern_template_name = self.get_first_template(templates)

        if not is_pattern(pattern_template_name):
            raise Http404

        template = get_template(pattern_template_name)
        pattern_config = get_pattern_config(pattern_template_name)

        context = self.get_context_data()
        context["viewports"] = get_viewports()
        context["pattern_templates"] = templates
        context["pattern_template_name"] = pattern_template_name
        context["pattern_source"] = renderer.get_pattern_source(template)
        context["pattern_config"] = escape(
            get_pattern_config_str(pattern_template_name)
        )
        context["pattern_name"] = pattern_config.get("name", pattern_template_name)
        context["pattern_status"] = get_pattern_status(pattern_config)
        context["pattern_markdown"] = get_pattern_markdown(pattern_template_name)

        return self.render_to_response(context)


class RenderPatternView(TemplateView):
    http_method_names = ("get",)
    template_name = get_pattern_base_template_name()

    @method_decorator(xframe_options_sameorigin)
    def get(self, request, pattern_template_name=None):
        ancestors = []
        try:
            rendered_pattern = render_pattern(
                request, pattern_template_name, ancestors=ancestors
            )
        except TemplateIsNotPattern as exc:
            raise Http404 from exc

        if set(ancestors).isdisjoint(get_base_template_names()):
            context = self.get_context_data()
            context["pattern_library_rendered_pattern"] = mark_safe(rendered_pattern)
            return self.render_to_response(context)

        return HttpResponse(rendered_pattern)


@csrf_exempt
def render_pattern_api(request):
    data = json.loads(request.body.decode("utf-8"))
    template_name = data["template_name"]
    config = data["config"]

    try:
        rendered_pattern = render_pattern(
            request, template_name, allow_non_patterns=False, config=config
        )
    except TemplateIsNotPattern as exc:
        raise Http404 from exc

    return HttpResponse(rendered_pattern)


def _pattern_group_listing(group, namespace):
    patterns = []
    for template in group["templates_stored"]:
        name = template.origin.template_name
        patterns.append(
            {
                "template_name": name,
                "name": str(template.pattern_name),
                "status": template.pattern_status or None,
                "url": reverse(f"{namespace}:display_pattern", args=[name]),
                "render_url": reverse(f"{namespace}:render_pattern", args=[name]),
            }
        )
    return {
        "groups": [
            {"name": name, **_pattern_group_listing(child, namespace)}
            for name, child in group["template_groups"].items()
        ],
        "patterns": patterns,
    }


@require_safe
def pattern_list_api(request):
    tree = get_renderer().get_pattern_templates()
    return JsonResponse(_pattern_group_listing(tree, request.resolver_match.namespace))


def _pattern_template_names(group):
    for template in group["templates_stored"]:
        yield template.origin.template_name
    for child in group["template_groups"].values():
        yield from _pattern_template_names(child)


@require_safe
def sitemap(request):
    root = ElementTree.Element(
        "urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
    )
    tree = get_renderer().get_pattern_templates()
    view_name = f"{request.resolver_match.namespace}:render_pattern"
    for template_name in dict.fromkeys(_pattern_template_names(tree)):
        path = reverse(view_name, args=[template_name])
        location = ElementTree.SubElement(ElementTree.SubElement(root, "url"), "loc")
        location.text = request.build_absolute_uri(path)
    return HttpResponse(
        ElementTree.tostring(root, encoding="utf-8", xml_declaration=True),
        content_type="application/xml",
    )
