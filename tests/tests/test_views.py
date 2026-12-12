from importlib import import_module, reload
from tempfile import TemporaryDirectory

from django.conf import settings
from django.test import SimpleTestCase

from bs4 import BeautifulSoup
from jinja2 import DictLoader, Environment, ModuleLoader

from pattern_library.context_modifiers import registry

from .utils import reverse, select_one


class ViewsTestCase(SimpleTestCase):
    def setUp(self):
        pattern_contexts = import_module("tests.pattern_contexts")
        registry.clear()
        registry.searched_for_modifiers = False
        # Import before clearing so a cold module cannot register modifiers twice.
        reload(pattern_contexts)
        registry.search_for_modifiers()

    def test_index(self):
        response = self.client.get(reverse("pattern_library:index"))
        self.assertEqual(response.status_code, 200)

        soup = BeautifulSoup(response.content, features="html.parser")
        headings = soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])
        self.assertEqual([heading.name for heading in headings], ["h1", "h2", "h3"])
        self.assertEqual(select_one(soup, "main.main")["aria-label"], "Pattern details")

    def test_pretty_names_from_context(self):
        test_molecule_display_url = reverse(
            "pattern_library:display_pattern",
            kwargs={
                "pattern_template_name": "patterns/molecules/test_molecule/test_molecule.html"
            },
        )
        test_molecule_render_url = reverse(
            "pattern_library:render_pattern",
            kwargs={
                "pattern_template_name": "patterns/molecules/test_molecule/test_molecule.html"
            },
        )

        response = self.client.get(test_molecule_display_url)
        self.assertEqual(response.status_code, 200)

        soup = BeautifulSoup(response.content, features="html.parser")

        display_link = select_one(soup, f'a[href="{test_molecule_display_url}"]')
        render_link = select_one(soup, f'a[href="{test_molecule_render_url}"]')

        self.assertEqual(display_link.text.strip(), "Pretty name for test molecule")
        self.assertEqual(render_link.text.strip(), "Pretty name for test molecule")

    def test_pretty_names_from_filename(self):
        pattern_path = "patterns/molecules/test_molecule/test_molecule_no_context.html"
        test_molecule_display_url = reverse(
            "pattern_library:display_pattern",
            kwargs={"pattern_template_name": pattern_path},
        )
        test_molecule_render_url = reverse(
            "pattern_library:render_pattern",
            kwargs={"pattern_template_name": pattern_path},
        )

        response = self.client.get(test_molecule_display_url)
        self.assertEqual(response.status_code, 200)

        soup = BeautifulSoup(response.content, features="html.parser")

        display_link = select_one(
            soup, f'.list__item>a[href="{test_molecule_display_url}"]'
        )
        render_link = select_one(soup, f'a[href="{test_molecule_render_url}"]')

        self.assertEqual(display_link.text.strip(), "test_molecule_no_context.html")
        self.assertEqual(render_link.text.strip(), pattern_path)

    def test_pretty_names_from_filename_containing_dashes(self):
        pattern_path = "patterns/molecules/test-molecule/test-molecule.html"
        test_molecule_display_url = reverse(
            "pattern_library:display_pattern",
            kwargs={"pattern_template_name": pattern_path},
        )
        test_molecule_render_url = reverse(
            "pattern_library:render_pattern",
            kwargs={"pattern_template_name": pattern_path},
        )

        response = self.client.get(test_molecule_display_url)
        self.assertEqual(response.status_code, 200)

        soup = BeautifulSoup(response.content, features="html.parser")

        display_link = select_one(
            soup, f'.list__item>a[href="{test_molecule_display_url}"]'
        )
        render_link = select_one(soup, f'a[href="{test_molecule_render_url}"]')

        self.assertEqual(display_link.text.strip(), "test-molecule.html")
        self.assertEqual(render_link.text.strip(), pattern_path)

    def test_includes(self):
        pattern_path = "patterns/atoms/test_includes/test_includes.html"
        display_url = reverse(
            "pattern_library:display_pattern",
            kwargs={"pattern_template_name": pattern_path},
        )
        render_url = reverse(
            "pattern_library:render_pattern",
            kwargs={"pattern_template_name": pattern_path},
        )

        display_response = self.client.get(display_url)
        self.assertEqual(display_response.status_code, 200)

        render_response = self.client.get(render_url)
        self.assertEqual(render_response.status_code, 200)
        self.assertContains(render_response, "SHOWME")
        self.assertNotContains(render_response, "HIDEME")
        self.assertContains(render_response, "included content from variable")

    def test_page(self):
        test_page_render_url = reverse(
            "pattern_library:render_pattern",
            kwargs={"pattern_template_name": "patterns/pages/test_page/test_page.html"},
        )
        response = self.client.get(test_page_render_url)

        self.assertContains(response, "<title>Page</title>")

    def test_demo_page_headings(self):
        for template_name, page_title, expected_headings in [
            (
                "patterns/pages/people/person_page.html",
                "John Doe",
                ["h1", "h2", "h2", "h2", "h2", "h2"],
            ),
            (
                "patterns/pages/test_page/test_page.html",
                "Test page",
                ["h1", "h2", "h2", "h2", "h2"],
            ),
            (
                "patterns_jinja/pages/test_page/test_page.html",
                "Jinja test page",
                ["h1", "h2", "h2", "h2", "h2"],
            ),
        ]:
            with self.subTest(template_name=template_name):
                response = self.client.get(
                    reverse(
                        "pattern_library:render_pattern",
                        kwargs={"pattern_template_name": template_name},
                    )
                )
                self.assertEqual(response.status_code, 200)

                soup = BeautifulSoup(response.content, features="html.parser")
                headings = soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])
                self.assertEqual(
                    [heading.name for heading in headings], expected_headings
                )
                self.assertEqual(headings[0].get_text(strip=True), page_title)

    def test_search_page_headings(self):
        for template_name in [
            "patterns/pages/search/search.html",
            "patterns_jinja/pages/search/search.html",
        ]:
            with self.subTest(template_name=template_name):
                response = self.client.get(
                    reverse(
                        "pattern_library:render_pattern",
                        kwargs={"pattern_template_name": template_name},
                    )
                )
                self.assertEqual(response.status_code, 200)

                soup = BeautifulSoup(response.content, features="html.parser")
                headings = soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])
                self.assertEqual(
                    [heading.name for heading in headings], ["h1", "h2", "h2"]
                )

    def test_page_has_single_top_level_main_and_heading(self):
        response = self.client.get(
            reverse(
                "pattern_library:render_pattern",
                kwargs={
                    "pattern_template_name": "patterns/pages/forms/example_form.html"
                },
            )
        )
        soup = BeautifulSoup(response.content, features="html.parser")

        mains = soup.find_all("main")
        self.assertEqual(len(mains), 1)
        self.assertIsNone(mains[0].find_parent("main"))
        self.assertEqual(len(soup.find_all("h1")), 1)

    def test_full_pages_have_single_top_level_main(self):
        for template_name in [
            "patterns/pages/search/search.html",
            "patterns_jinja/pages/search/search.html",
            "patterns_jinja/pages/test_page/test_page.html",
        ]:
            with self.subTest(template_name=template_name):
                response = self.client.get(
                    reverse(
                        "pattern_library:render_pattern",
                        kwargs={"pattern_template_name": template_name},
                    )
                )
                self.assertEqual(response.status_code, 200)

                soup = BeautifulSoup(response.content, features="html.parser")
                mains = soup.find_all("main")
                self.assertEqual(len(mains), 1)
                self.assertIsNone(mains[0].find_parent("main"))

    def test_jinja_accordion_icons_have_symbols(self):
        response = self.client.get(
            reverse(
                "pattern_library:render_pattern",
                kwargs={
                    "pattern_template_name": "patterns_jinja/pages/test_page/test_page.html"
                },
            )
        )
        soup = BeautifulSoup(response.content, "html.parser")
        icons = soup.select("button .accordion__icon use")
        self.assertEqual(len(icons), 4)
        for icon in icons:
            self.assertIsNotNone(soup.find("symbol", id=icon["xlink:href"][1:]))

    def test_jinja_conditional_inheritance_with_source_and_compiled_loaders(self):
        name = "patterns_jinja/pages/conditional.html"
        # The Django backend also has patterns/base_page.html and takes precedence
        # for top-level lookups. Only the Jinja copy belongs in this render.
        source = DictLoader(
            {
                name: '{% if request.GET.full %}{% extends "patterns/base_page.html" %}{% endif %}'
                '{% block content %}{% include "included.html" %}{% endblock %}',
                "patterns/base_page.html": "<title>Jinja layout</title><main>{% block content %}{% endblock %}</main>",
                "included.html": '{% extends "included-base.html" %}',
                "included-base.html": "<p>Included content</p>",
            }
        )
        url = reverse(
            "pattern_library:render_pattern", kwargs={"pattern_template_name": name}
        )
        config = {
            **settings.PATTERN_LIBRARY,
            "BASE_TEMPLATE_NAMES": ["patterns/base_page.html", "included-base.html"],
        }
        with TemporaryDirectory() as compiled:
            Environment(loader=source, autoescape=True).compile_templates(
                compiled, zip=None, ignore_errors=False
            )
            for loader in (source, ModuleLoader(compiled)):
                backend = {
                    "BACKEND": "django.template.backends.jinja2.Jinja2",
                    "OPTIONS": {"loader": loader},
                }
                with (
                    self.subTest(loader=type(loader).__name__),
                    self.settings(
                        TEMPLATES=[settings.TEMPLATES[0], backend],
                        PATTERN_LIBRARY=config,
                    ),
                ):
                    for query, title in [
                        ({"full": "1"}, "Jinja layout"),
                        ({}, "Fragment"),
                    ]:
                        response = self.client.get(url, query)
                        soup = BeautifulSoup(response.content, "html.parser")
                        self.assertEqual(select_one(soup, "title").get_text(), title)
                        self.assertEqual(len(soup.select("main")), 1)
                        self.assertEqual(
                            select_one(soup, "main p").get_text(), "Included content"
                        )

    def test_fragments(self):
        for template_name in [
            "patterns/atoms/test_atom/test_atom.html",
            "patterns/molecules/test_molecule/test_molecule.html",
            "patterns/molecules/test-molecule/test-molecule.html",
        ]:
            with self.subTest(template_name=template_name):
                self.assertContains(
                    self.client.get(
                        reverse(
                            "pattern_library:render_pattern",
                            kwargs={"pattern_template_name": template_name},
                        ),
                    ),
                    "<title>Fragment</title>",
                )

    def test_fragment_extended_from_variable(self):
        self.assertContains(
            self.client.get(
                reverse(
                    "pattern_library:render_pattern",
                    kwargs={
                        "pattern_template_name": "patterns/atoms/test_extends/extended.html"
                    },
                ),
            ),
            "base content - extended content",
        )


class APIViewsTestCase(SimpleTestCase):
    def test_renders_with_tag_overrides(self):
        api_endpoint = reverse("pattern_library:render_pattern_api")
        response = self.client.post(
            api_endpoint,
            content_type="application/json",
            data={
                "template_name": "patterns/molecules/button/button.html",
                "config": {
                    "context": {"target_page": {"title": "API"}},
                    "tags": {"pageurl": {"target_page": {"raw": "/hello-api"}}},
                },
            },
        )
        self.assertContains(response, "/hello-api")

    def test_404(self):
        api_endpoint = reverse("pattern_library:render_pattern_api")
        response = self.client.post(
            api_endpoint,
            content_type="application/json",
            data={
                "template_name": "doesnotexist.html",
                "config": {},
            },
        )
        self.assertEqual(response.status_code, 404)
