from types import SimpleNamespace
from typing import cast
from unittest import TestCase

from django.test import override_settings

from hypothesis import example, given
from hypothesis import strategies as st

from pattern_library.utils import (
    PatternEntry,
    PatternGroup,
    get_renderer,
    sort_pattern_entries,
)


class PatternDiscoveryProperties(TestCase):
    @example(names={"z.html": "Straße", "a.html": "STRASSE"})
    @given(
        names=st.dictionaries(
            st.from_regex(r"[a-z]{1,8}\.html", fullmatch=True),
            st.text(min_size=1, max_size=20),
            max_size=8,
        )
    )
    def test_group_order_is_independent_of_discovery_order(self, names):
        templates = [
            cast(
                PatternEntry,
                SimpleNamespace(
                    pattern_filename=filename,
                    pattern_name=name,
                    pattern_status="",
                    origin=SimpleNamespace(template_name=filename),
                ),
            )
            for filename, name in names.items()
        ]
        child: PatternGroup = {
            "templates_stored": list(reversed(templates)),
            "template_groups": {},
        }
        group: PatternGroup = {
            "templates_stored": templates,
            "template_groups": {"child": child},
        }

        sort_pattern_entries(group)

        expected = sorted(
            names, key=lambda filename: (names[filename].casefold(), filename)
        )
        for level in [group, child]:
            self.assertEqual(
                [template.pattern_filename for template in level["templates_stored"]],
                expected,
            )

    @given(
        sections=st.lists(st.sampled_from(["atoms", "molecules", "pages"]), unique=True)
    )
    def test_discovery_respects_configured_section_selection_and_order(self, sections):
        configuration = [(section, [f"patterns/{section}"]) for section in sections]
        with override_settings(PATTERN_LIBRARY={"SECTIONS": configuration}):
            tree = get_renderer().get_pattern_templates()

        self.assertEqual(list(tree["template_groups"]), sections)
