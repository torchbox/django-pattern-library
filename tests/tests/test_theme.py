from tempfile import TemporaryDirectory

from django.core.exceptions import ImproperlyConfigured
from django.template import Context, Template
from django.template.loader import render_to_string
from django.test import SimpleTestCase, override_settings

from bs4 import BeautifulSoup

from .utils import select_one


class PatternLibraryThemeTests(SimpleTestCase):
    def render_css(self):
        return Template(
            "{% load pattern_library_tags %}{% pattern_library_custom_css %}"
        ).render(Context())

    def test_default_theme(self):
        soup = BeautifulSoup(
            render_to_string("pattern_library/base.html"), "html.parser"
        )
        self.assertEqual(
            select_one(soup, "h1").get_text(strip=True), "Django Pattern Library"
        )
        self.assertEqual(select_one(soup, "title").string, "Django Pattern Library")
        self.assertEqual(
            [link["href"] for link in soup.select('link[rel="stylesheet"]')],
            ["/static/pattern_library/dist/bundle.css"],
        )

    @override_settings(
        STATIC_URL="/assets/",
        PATTERN_LIBRARY={"CUSTOM_CSS": "css/brand.css"},
    )
    def test_single_stylesheet(self):
        self.assertHTMLEqual(
            self.render_css(), '<link rel="stylesheet" href="/assets/css/brand.css">'
        )

    @override_settings(
        PATTERN_LIBRARY={
            "CUSTOM_CSS": ["css/brand.css", "css/library.css"],
            "SITE_TITLE": "Design <em>system</em>",
        }
    )
    def test_theme_with_template_overrides(self):
        template = Template(
            """
            {% extends "pattern_library/base.html" %}
            {% block custom_extra_css %}<link rel="stylesheet" href="/last.css">{% endblock %}
            {% block custom_extra_js %}<script src="/project.js"></script>{% endblock %}
            {% block custom_nav_item %}<li>Project navigation</li>{% endblock %}
            {% block custom_sidebar_content %}<p>Project sidebar</p>{% endblock %}
            """
        )
        soup = BeautifulSoup(template.render(Context()), "html.parser")
        self.assertEqual(
            [link["href"] for link in soup.select('head link[rel="stylesheet"]')],
            [
                "/static/pattern_library/dist/bundle.css",
                "/static/css/brand.css",
                "/static/css/library.css",
                "/last.css",
            ],
        )
        self.assertEqual(select_one(soup, "h1").string, "Design <em>system</em>")
        self.assertEqual(
            select_one(soup, "title").string, select_one(soup, "h1").string
        )
        select_one(soup, 'head script[src="/project.js"]')
        self.assertEqual(select_one(soup, "nav li").string, "Project navigation")
        self.assertEqual(select_one(soup, "aside p").string, "Project sidebar")

    @override_settings(
        DEBUG=False,
        STORAGES={
            "staticfiles": {
                "BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"
            }
        },
        PATTERN_LIBRARY={"CUSTOM_CSS": "missing.css"},
    )
    def test_missing_manifest_entry(self):
        with (
            TemporaryDirectory() as root,
            self.settings(STATIC_ROOT=root),
            self.assertRaisesMessage(ValueError, "missing.css"),
        ):
            self.render_css()

    def test_invalid_stylesheet_settings(self):
        for paths in ({"path": "brand.css"}, ["brand.css", None]):
            with (
                self.subTest(paths=paths),
                self.settings(PATTERN_LIBRARY={"CUSTOM_CSS": paths}),
                self.assertRaisesMessage(ImproperlyConfigured, "CUSTOM_CSS"),
            ):
                self.render_css()
