import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.conf import settings
from django.test import SimpleTestCase, override_settings

from pattern_library.utils import (
    get_pattern_config_str,
    get_renderer,
    get_template_dirs,
)


class TestGetTemplateAncestors(SimpleTestCase):
    def setUp(self):
        self.renderer = get_renderer()

    def test_page(self):
        self.assertEqual(
            self.renderer.get_template_ancestors(
                "patterns/pages/test_page/test_page.html"
            ),
            [
                "patterns/pages/test_page/test_page.html",
                "patterns/base_page.html",
                "patterns/base.html",
            ],
        )

    def test_fragment(self):
        self.assertEqual(
            self.renderer.get_template_ancestors(
                "patterns/atoms/test_atom/test_atom.html"
            ),
            [
                "patterns/atoms/test_atom/test_atom.html",
            ],
        )

    def test_jinja_page(self):
        self.assertEqual(
            self.renderer.get_template_ancestors(
                "patterns_jinja/pages/test_page/test_page.html"
            ),
            [
                "patterns_jinja/pages/test_page/test_page.html",
                "patterns_jinja/base_page_jinja.html",
                "patterns_jinja/base_jinja.html",
            ],
        )

    def test_jinja_parent_template_from_variable(self):
        self.assertEqual(
            self.renderer.get_template_ancestors(
                "patterns_jinja/components/test_extends/extended.html",
                context={"parent_template_name": "patterns_jinja/base_jinja.html"},
            ),
            [
                "patterns_jinja/components/test_extends/extended.html",
                "patterns_jinja/base_jinja.html",
            ],
        )

    def test_parent_template_from_variable(self):
        self.assertEqual(
            self.renderer.get_template_ancestors(
                "patterns/atoms/test_extends/extended.html",
                context={"parent_template_name": "patterns/base.html"},
            ),
            [
                "patterns/atoms/test_extends/extended.html",
                "patterns/base.html",
            ],
        )


class TestGetTemplateDirs(SimpleTestCase):
    def get_relative_template_dirs(self):
        """Make paths relative with a predefined root so we can use them in assertions."""
        base = os.path.dirname(settings.BASE_DIR)
        dirs = get_template_dirs()
        return ["/".join(str(d).replace(base, "dpl").split("/")[-4:]) for d in dirs]

    @override_settings(
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "APP_DIRS": True,
            },
        ]
    )
    def test_get_template_dirs_app_dirs(self):
        self.assertListEqual(
            self.get_relative_template_dirs(),
            [
                "django/contrib/auth/templates",
                "dpl/pattern_library/templates",
                "dpl/tests/templates",
            ],
        )

    @override_settings(
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "DIRS": [os.path.join(settings.BASE_DIR, "templates")],
                "APP_DIRS": True,
            },
        ]
    )
    def test_get_template_dirs_deduplicates_dirs_and_app_dirs(self):
        self.assertListEqual(
            self.get_relative_template_dirs(),
            [
                "dpl/tests/templates",
                "django/contrib/auth/templates",
                "dpl/pattern_library/templates",
            ],
        )

    @override_settings(
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.jinja2.Jinja2",
                "APP_DIRS": True,
                "OPTIONS": {
                    "environment": "tests.jinja2.environment",
                },
            },
        ]
    )
    def test_get_template_dirs_jinja_app_dirs(self):
        self.assertListEqual(
            self.get_relative_template_dirs(),
            [
                "dpl/tests/jinja2",
            ],
        )

    @override_settings(
        TEMPLATES=[
            {
                "NAME": "one",
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "DIRS": [os.path.join(settings.BASE_DIR, "test_one", "templates")],
                "APP_DIRS": True,
            },
            {
                "NAME": "two",
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "DIRS": [os.path.join(settings.BASE_DIR, "test_two", "templates")],
            },
        ]
    )
    def test_get_template_dirs_list_dirs(self):
        self.assertListEqual(
            self.get_relative_template_dirs(),
            [
                "dpl/tests/test_one/templates",
                "django/contrib/auth/templates",
                "dpl/pattern_library/templates",
                "dpl/tests/templates",
                "dpl/tests/test_two/templates",
            ],
        )

    @override_settings(
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "APP_DIRS": True,
                "DIRS": [os.path.join(settings.BASE_DIR, "test_one", "templates")],
            },
            {
                "BACKEND": "django.template.backends.jinja2.Jinja2",
                "APP_DIRS": True,
                "DIRS": [os.path.join(settings.BASE_DIR, "test_one", "templates")],
            },
        ]
    )
    def test_get_template_dirs_with_two_engines(self):
        self.assertListEqual(
            self.get_relative_template_dirs(),
            [
                "dpl/tests/test_one/templates",
                "django/contrib/auth/templates",
                "dpl/pattern_library/templates",
                "dpl/tests/templates",
                "dpl/tests/jinja2",
            ],
        )


class TestGetPatternConfigStr(SimpleTestCase):
    def test_not_existing_template(self):
        result = get_pattern_config_str("doesnotexist")

        self.assertEqual(result, "")

    def test_atom_yaml(self):
        result = get_pattern_config_str("patterns/atoms/test_atom/test_atom.html")

        self.assertNotEqual(result, "")
        self.assertIn("atom_var value from test_atom.yaml", result)

    def test_atom_yml(self):
        result = get_pattern_config_str(
            "patterns/atoms/test_atom_yml/test_atom_yml.html"
        )

        self.assertNotEqual(result, "")
        self.assertIn("atom_var value from test_atom.yml", result)


class TestGetPatternTemplates(SimpleTestCase):
    @override_settings(
        PATTERN_LIBRARY={
            "SECTIONS": [("z_section", ["z"]), ("a_section", ["a"])],
        }
    )
    def test_sorts_patterns_by_display_name_without_reordering_sections(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "z" / "nested" / "deep").mkdir(parents=True)
            (root / "a").mkdir()
            for filename in (
                "z/z_first_filename.html",
                "z/a_last_filename.html",
                "z/b_middle.html",
                "z/nested/deep/z.html",
                "z/nested/deep/a.html",
                "a/only.html",
            ):
                (root / filename).touch()
            (root / "z/z_first_filename.yaml").write_text(
                "name: Alpha\n", encoding="utf-8"
            )
            (root / "z/a_last_filename.yaml").write_text(
                "name: Zebra\n", encoding="utf-8"
            )
            walk = [
                (root / "a", [], ["only.html"]),
                (
                    root / "z",
                    ["nested"],
                    ["a_last_filename.html", "b_middle.html", "z_first_filename.html"],
                ),
                (root / "z/nested/deep", [], ["z.html", "a.html"]),
            ]
            with (
                self.settings(
                    TEMPLATES=[
                        {
                            "BACKEND": "django.template.backends.django.DjangoTemplates",
                            "DIRS": [root],
                        },
                    ]
                ),
                patch("pattern_library.utils.get_template_dirs", return_value=[root]),
            ):
                with patch("pattern_library.utils.os.walk", return_value=walk):
                    groups = get_renderer().get_pattern_templates()["template_groups"]

        self.assertEqual(list(groups), ["z_section", "a_section"])
        z_groups = groups["z_section"]["template_groups"]
        self.assertEqual(
            [template.pattern_name for template in z_groups["."]["templates_stored"]],
            ["Alpha", "b_middle.html", "Zebra"],
        )
        deep = z_groups["nested"]["template_groups"]["deep"]
        self.assertEqual(
            [template.pattern_name for template in deep["templates_stored"]],
            ["a.html", "z.html"],
        )
