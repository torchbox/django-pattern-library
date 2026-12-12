from types import SimpleNamespace

from django.conf import settings
from django.template.loader import render_to_string
from django.test import SimpleTestCase, override_settings

from bs4 import BeautifulSoup

from pattern_library.utils import section_for

from .utils import reverse


class SectionPathMatchingTests(SimpleTestCase):
    def test_matches_mixed_separator_styles(self):
        for configured in ("patterns/atoms", r"patterns\atoms"):
            with self.subTest(configured=configured), override_settings(
                PATTERN_LIBRARY={"SECTIONS": [("atoms", [configured])]}
            ):
                for discovered in (
                    "patterns/atoms/example",
                    r"patterns\atoms\example",
                    r"patterns\atoms/example",
                ):
                    with self.subTest(discovered=discovered):
                        self.assertEqual(section_for(discovered), ("atoms", configured))

    @override_settings(PATTERN_LIBRARY={"SECTIONS": [("atoms", ["patterns/atoms"])]})
    def test_unrelated_path_is_not_a_match(self):
        self.assertEqual(section_for(r"patterns\molecules\example"), (None, None))


class SectionsTestCase(SimpleTestCase):
    def get_sections(self):
        response = self.client.get(reverse("pattern_library:index"))
        self.assertEqual(response.status_code, 200)

        soup = BeautifulSoup(response.content, features="html.parser")
        sidebar_nav = soup.select_one("#sidebar-nav")
        sections = [
            h.text.strip()
            for h in sidebar_nav.find_all("button", {"class": "list__button--parent"})
        ]

        return sections

    def test_just_atoms(self):
        pl_settings = settings.PATTERN_LIBRARY

        with override_settings(
            PATTERN_LIBRARY={
                "TEMPLATE_DIR": pl_settings["TEMPLATE_DIR"],
                "SECTIONS": [
                    ("atoms", ["patterns/atoms"]),
                ],
            }
        ):
            # Check the section list in the sidebar only contains the Atoms sections
            sections = self.get_sections()
            self.assertListEqual(sections, ["Atoms"])

            # Check a pattern from Atoms can be rendered
            test_atom_render_url = reverse(
                "pattern_library:render_pattern",
                kwargs={
                    "pattern_template_name": "patterns/atoms/test_atom/test_atom.html"
                },
            )

            response = self.client.get(test_atom_render_url)
            self.assertEqual(response.status_code, 200)

            # Check a pattern from Molecules cannot be rendered
            test_molecule_render_url = reverse(
                "pattern_library:render_pattern",
                kwargs={
                    "pattern_template_name": "patterns/molecules/test_molecule/test_molecule.html"
                },
            )

            response = self.client.get(test_molecule_render_url)
            self.assertEqual(response.status_code, 404)

    def test_only_single_pattern_leaf_groups_skip_the_disclosure(self):
        response = self.client.get(reverse("pattern_library:index"))
        soup = BeautifulSoup(response.content, "html.parser")
        nav = soup.select_one("#sidebar-nav")
        single = nav.find("a", id="patterns/molecules/button/button.html")
        self.assertEqual(
            single.find_parent("ul")
            .find_previous_sibling("button")
            .get_text(strip=True),
            "Molecules",
        )
        multiple = nav.find(
            "a", id="patterns/molecules/test_molecule/test_molecule.html"
        )
        self.assertEqual(
            multiple.find_parent("ul")
            .find_previous_sibling("button")
            .get_text(strip=True),
            "test_molecule",
        )

        group = response.context["pattern_templates"]["template_groups"]["molecules"]
        leaf = group["template_groups"]["button"]
        html = render_to_string(
            "pattern_library/pattern_group.html",
            {
                "groups": {
                    "outer": {
                        "template_groups": {"inner": leaf},
                        "templates_stored": [],
                    }
                }
            },
        )
        nested = BeautifulSoup(html, "html.parser")
        self.assertEqual(
            [b.get_text(strip=True) for b in nested.find_all("button")], ["outer"]
        )
        self.assertEqual(len(nested.find_all("a")), 1)

    def test_names_shared_by_singleton_siblings_include_the_folder(self):
        groups = {}
        for folder in ("banner", "card"):
            template_name = f"patterns/molecules/{folder}/index.html"
            groups[folder] = {
                "template_groups": {},
                "templates_stored": [
                    SimpleNamespace(
                        pattern_name="index.html",
                        origin={"template_name": template_name},
                    )
                ],
            }

        html = render_to_string(
            "pattern_library/pattern_group.html", {"groups": groups}
        )
        nav = BeautifulSoup(html, "html.parser")
        self.assertEqual(
            [link.get_text(strip=True) for link in nav.find_all("a")],
            ["index.html (banner)", "index.html (card)"],
        )
        self.assertIsNone(nav.find("button"))
