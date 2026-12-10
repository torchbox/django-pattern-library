from unittest.mock import patch

from django.shortcuts import render
from django.template.loader import get_template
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


@override_settings(
    TEMPLATES=[
        {
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "OPTIONS": {
                "loaders": [
                    (
                        "django.template.loaders.locmem.Loader",
                        {
                            "caller.html": '{% load test_tags %}{% error_tag "item" %}',
                            "replacement.html": (
                                "{{ heading }}|{{ items|join:',' }}|"
                                "{{ options.title }}|{{ options.keep }}|"
                                '{% load test_tags %}{% error_tag "nested" %}'
                            ),
                        },
                    )
                ]
            },
        }
    ]
)
class TagContextOverrideTests(SimpleTestCase):
    def render_override(self, overrides=None):
        config = {
            "context": {
                "heading": "Default",
                "items": ["one", "two"],
                "options": {"title": "Original", "keep": "Retained"},
            },
            "tags": {"error_tag": {'"nested"': {"raw": "Nested stub"}}},
        }
        tag = {"template_name": "replacement.html"}
        if overrides is not None:
            tag["context_override"] = overrides
        with (
            patch("pattern_library.utils.get_pattern_config", return_value=config),
            patch(
                "pattern_library.monkey_utils.get_pattern_config",
                return_value=config,
                create=True,
            ),
        ):
            rendered = get_template("caller.html").render(
                {
                    get_pattern_context_var_name(): True,
                    "heading": "Parent must not leak",
                    "__pattern_library_tag_overrides": {"error_tag": {'"item"': tag}},
                }
            )
        if overrides is not None:
            self.assertEqual(config["context"]["heading"], "Default")
            self.assertEqual(config["context"]["options"]["title"], "Original")
            self.assertNotIn(get_pattern_context_var_name(), config["context"])
        return rendered

    def test_context_override_scalars_lists_and_dictionaries(self):
        self.assertEqual(
            self.render_override(
                {
                    "heading": "Specific",
                    "items": ["replacement"],
                    "options": {"title": "Overridden"},
                }
            ),
            "Specific|replacement|Overridden|Retained|Nested stub",
        )

    def test_empty_context_override_preserves_yaml(self):
        self.assertEqual(
            self.render_override({}),
            "Default|one,two|Original|Retained|Nested stub",
        )

    def test_no_context_override_preserves_yaml(self):
        self.assertEqual(
            self.render_override(),
            "Default|one,two|Original|Retained|Nested stub",
        )

    def test_falsey_override_values_replace_defaults(self):
        self.assertEqual(
            self.render_override({"heading": "", "items": [], "options": None}),
            "||||Nested stub",
        )


class TagsTestFailCase(SimpleTestCase):
    def test_bad_default_html_warning(self):
        """
        Test that the library raises a warning when passing a non-string `default_html` argument to `override_tag`
        in Django < 4.0
        """
        with patch("django.VERSION", (3, 2, 0, "final", 0)):
            with self.assertWarns(Warning) as cm:
                template_name = (
                    "patterns/atoms/tags_test_atom/invalid_tags_test_atom.html.fail"
                )
                request = RequestFactory().get("/")

                # Rendering the template with a non-string `default_html` argument will cause Django >= 4 to raise
                # a `TypeError`, which we need to catch and ignore in order to check that the warning is raised
                try:
                    render(
                        request,
                        template_name,
                        context={get_pattern_context_var_name(): True},
                    )
                except TypeError:
                    pass

            self.assertIn(
                "default_html argument to override_tag should be a string to ensure compatibility with Django",
                str(cm.warnings[0]),
            )

    def test_bad_default_html_error(self):
        """
        Test that the library raises a TypeError when passing a non-string `default_html` argument to `override_tag`
        in Django >= 4.0
        """
        with patch("django.VERSION", (4, 2, 0, "final", 0)):
            with self.assertRaises(TypeError) as cm:
                template_name = (
                    "patterns/atoms/tags_test_atom/invalid_tags_test_atom.html.fail"
                )
                request = RequestFactory().get("/")
                render(
                    request,
                    template_name,
                    context={get_pattern_context_var_name(): True},
                )
            self.assertIn(
                "default_html argument to override_tag must be a string",
                str(cm.exception),
            )
