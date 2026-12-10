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
        for section_index, group_name, template_name, display_name in [
            (
                0,
                "test_custom_yaml_tag",
                "patterns/atoms/test_custom_yaml_tag/test_custom_yaml_tag.html",
                "Custom YAML tag",
            ),
            (
                3,
                "button",
                "patterns_jinja/components/button/button.html",
                "button.html",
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
