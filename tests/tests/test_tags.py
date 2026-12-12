from django.shortcuts import render
from django.test import RequestFactory, SimpleTestCase, override_settings

from pattern_library import get_pattern_context_var_name
from pattern_library.utils import render_pattern

from .utils import reverse


class TagsTestCase(SimpleTestCase):
    def test_falsey_raw_values_for_tag_output(self):
        response = self.client.get(
            reverse(
                "pattern_library:render_pattern",
                kwargs={
                    "pattern_template_name": "patterns/atoms/tags_test_atom/tags_test_atom.html"
                },
            )
        )
        self.assertContains(response, "SANDWICH")
        self.assertContains(response, "SANDNoneWICH")
        self.assertContains(response, "SAND0WICH")

    def test_default_html_override(self):
        response = self.client.get(
            reverse(
                "pattern_library:render_pattern",
                kwargs={
                    "pattern_template_name": "patterns/atoms/tags_test_atom/tags_test_atom.html"
                },
            )
        )

        self.assertContains(response, "POTAexampleTO")
        self.assertContains(response, "POTAanother_exampleTO")
        self.assertContains(response, "POTAhttps://potato.comTO")

    def test_falsey_default_html_overide(self):
        response = self.client.get(
            reverse(
                "pattern_library:render_pattern",
                kwargs={
                    "pattern_template_name": "patterns/atoms/tags_test_atom/tags_test_atom.html"
                },
            )
        )
        self.assertContains(response, "POTATO1")
        self.assertContains(response, "POTANoneTO2")
        self.assertContains(response, "POTA0TO3")


@override_settings(
    TEMPLATES=[
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "OPTIONS": {
                "builtins": ["pattern_library.loader_tags"],
                "loaders": [
                    (
                        "django.template.loaders.locmem.Loader",
                        {
                            "patterns/atoms/page.html": '{% include "patterns/atoms/cta.html" %}',
                            "patterns/atoms/isolated.html": '{% include "patterns/atoms/cta.html" only %}',
                            "patterns/atoms/cta.html": (
                                "{% load test_tags %}{% for button in buttons %}"
                                "{% pageurl button %}{% endfor %}"
                            ),
                            "patterns/atoms/cta.yaml": (
                                "context:\n  buttons: [one, two]\n"
                                "tags:\n  pageurl:\n    button:\n"
                                "      template_name: patterns/atoms/button.html"
                            ),
                            "patterns/atoms/host.html": '{% include "patterns/atoms/extending.html" %}',
                            "patterns/atoms/extending.html": '{% extends "patterns/atoms/layout.html" %}',
                            "patterns/atoms/extending.yaml": "tags:\n  pageurl:\n    button:\n      raw: wrong",
                            "patterns/atoms/layout.html": "{% load test_tags %}{% pageurl button %}",
                            "patterns/atoms/button.html": "<button>{{ label }}</button>",
                            "patterns/atoms/button.yaml": "context:\n  label: Yes!",
                            "patterns/atoms/default.html": "{% load test_tags %}{% default_html_tag %}",
                            "patterns/atoms/default.yaml": "tags:\n  default_html_tag:",
                            "patterns/atoms/includes_default.html": '{% include "patterns/atoms/default.html" %}',
                            "patterns/atoms/empty_tags.html": "{% load test_tags %}{% default_html_tag %}",
                            "patterns/atoms/empty_tags.yaml": "tags:",
                            "patterns/atoms/includes_empty_tags.html": '{% include "patterns/atoms/empty_tags.html" %}',
                        },
                    )
                ],
            },
        }
    ]
)
class IncludedTagOverridesTestCase(SimpleTestCase):
    def test_included_pattern_uses_its_own_tag_override(self):
        expected = "<button>Yes!</button>" * 2
        for name in ("cta", "page", "isolated"):
            with self.subTest(name=name):
                output = render_pattern(None, f"patterns/atoms/{name}.html")
                self.assertEqual(output, expected)

    def test_null_tag_section_uses_registered_default(self):
        for name in ("default", "includes_default"):
            with self.subTest(name=name):
                output = render_pattern(None, f"patterns/atoms/{name}.html")
                self.assertEqual(output, "https://potato.com")

    def test_empty_tags_mapping_uses_registered_default(self):
        for name in ("empty_tags", "includes_empty_tags"):
            with self.subTest(name=name):
                output = render_pattern(None, f"patterns/atoms/{name}.html")
                self.assertEqual(output, "https://potato.com")

    def test_null_parent_tag_section_keeps_included_override(self):
        config = {"tags": {"pageurl": None}}
        self.assertEqual(
            render_pattern(None, "patterns/atoms/page.html", config=config),
            "<button>Yes!</button>" * 2,
        )

    def test_parent_override_for_other_arguments_keeps_child_default(self):
        config = {"tags": {"pageurl": {"other": {"raw": "parent"}}}}
        self.assertEqual(
            render_pattern(None, "patterns/atoms/page.html", config=config),
            "<button>Yes!</button>" * 2,
        )

    def test_included_defaults_do_not_change_tags_from_an_extended_template(self):
        self.assertEqual(render_pattern(None, "patterns/atoms/host.html"), "/page/url")

    def test_parent_override_still_takes_precedence(self):
        config = {"tags": {"pageurl": {"button": {"raw": "parent"}}}}
        self.assertEqual(
            render_pattern(None, "patterns/atoms/page.html", config=config),
            "parentparent",
        )
        self.assertEqual(
            render_pattern(None, "patterns/atoms/isolated.html", config=config),
            "<button>Yes!</button>" * 2,
        )


class TagsTestFailCase(SimpleTestCase):
    def test_bad_default_html_error(self):
        template_name = "patterns/atoms/tags_test_atom/invalid_tags_test_atom.html.fail"
        with self.assertRaisesMessage(
            TypeError, "default_html argument to override_tag must be a string"
        ):
            render(
                RequestFactory().get("/"),
                template_name,
                context={get_pattern_context_var_name(): True},
            )
