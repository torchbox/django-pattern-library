from typing import ClassVar
from xml.etree import ElementTree

from django.test import SimpleTestCase, override_settings
from django.urls import include, path, reverse

urlpatterns = [
    path("first/", include("pattern_library.urls", namespace="first")),
    path("design/", include("pattern_library.urls", namespace="design")),
]


@override_settings(ROOT_URLCONF=__name__)
class PatternListTests(SimpleTestCase):
    def test_returns_navigation_tree_and_resolvable_links_for_this_mount(self):
        url = reverse("design:pattern_list_api")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")
        data = response.json()
        self.assertEqual(data["patterns"], [])
        self.assertEqual(
            [section["name"] for section in data["groups"]],
            ["atoms", "molecules", "pages", "jinja", "jinja pages"],
        )
        for section_index, group_name, template_name, display_name, status in [
            (
                0,
                "test_custom_yaml_tag",
                "patterns/atoms/test_custom_yaml_tag/test_custom_yaml_tag.html",
                "Custom YAML tag",
                None,
            ),
            (
                1,
                "accordion",
                "patterns/molecules/accordion/accordion.html",
                "accordion.html",
                "In review",
            ),
            (
                3,
                "button",
                "patterns_jinja/components/button/button.html",
                "button.html",
                None,
            ),
        ]:
            groups = data["groups"][section_index]["groups"]
            group = next(group for group in groups if group["name"] == group_name)
            self.assertEqual(group["groups"], [])
            self.assertEqual(
                group["patterns"],
                [
                    {
                        "name": display_name,
                        "status": status,
                        "template_name": template_name,
                        "url": f"/design/pattern/{template_name}",
                        "render_url": f"/design/render-pattern/{template_name}",
                    }
                ],
            )
            for key in ("url", "render_url"):
                self.assertEqual(
                    self.client.get(group["patterns"][0][key]).status_code, 200
                )

    @override_settings(PATTERN_LIBRARY={"SECTIONS": []})
    def test_empty_and_method_handling(self):
        url = reverse("first:pattern_list_api")
        self.assertEqual(self.client.get(url).json(), {"groups": [], "patterns": []})
        self.assertEqual(self.client.head(url).status_code, 200)
        self.assertEqual(self.client.post(url).status_code, 405)


@override_settings(ROOT_URLCONF=__name__)
class SitemapTests(SimpleTestCase):
    ns: ClassVar = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}

    @override_settings(ALLOWED_HOSTS=["design.example.org"])
    def test_absolute_render_urls_for_both_engines_in_this_mount(self):
        response = self.client.get(
            reverse("design:sitemap"),
            secure=True,
            headers={"host": "design.example.org"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/xml")
        root = ElementTree.fromstring(response.content)
        self.assertEqual(
            root.tag, "{http://www.sitemaps.org/schemas/sitemap/0.9}urlset"
        )
        locations = [loc.text for loc in root.findall("s:url/s:loc", self.ns)]
        prefix = "https://design.example.org/design/render-pattern/"
        self.assertIn(prefix + "patterns/molecules/button/button.html", locations)
        self.assertIn(
            prefix + "patterns_jinja/components/button/button.html", locations
        )
        self.assertTrue(
            all(
                location is not None and location.startswith(prefix)
                for location in locations
            )
        )
        self.assertEqual(len(locations), len(set(locations)))

    @override_settings(PATTERN_LIBRARY={"SECTIONS": []})
    def test_empty_and_method_handling(self):
        url = reverse("first:sitemap")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(ElementTree.fromstring(response.content)), [])
        self.assertEqual(self.client.post(url).status_code, 405)
