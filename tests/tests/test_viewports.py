from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from bs4 import BeautifulSoup

from .utils import reverse


class ViewportsTests(SimpleTestCase):
    def rendered_presets(self):
        response = self.client.get(reverse("pattern_library:index"))
        self.assertEqual(response.status_code, 200)
        soup = BeautifulSoup(response.content, "html.parser")
        return [
            (button.get_text(), button["data-resize"], button["aria-pressed"])
            for button in soup.select(".js-resize-iframe")
        ]

    def test_defaults(self):
        self.assertEqual(
            self.rendered_presets(),
            [
                ("S", "320px", "false"),
                ("M", "768px", "false"),
                ("L", "1024px", "false"),
                ("Full", "100%", "true"),
            ],
        )

    def test_custom_presets(self):
        config = {"Small <screen>": {"width": 100}, "Desktop": {"width": 1440}}
        with self.settings(
            PATTERN_LIBRARY={**settings.PATTERN_LIBRARY, "VIEWPORTS": config}
        ):
            self.assertEqual(
                self.rendered_presets(),
                [
                    ("Small <screen>", "100px", "false"),
                    ("Desktop", "1440px", "false"),
                    ("Full", "100%", "true"),
                ],
            )

    def test_no_presets(self):
        with self.settings(
            PATTERN_LIBRARY={**settings.PATTERN_LIBRARY, "VIEWPORTS": {}}
        ):
            self.assertEqual(self.rendered_presets(), [("Full", "100%", "true")])

    def test_invalid_presets(self):
        for config in (
            [],
            {"Full": {"width": 100}},
            {"": {}},
            {"S": 320},
            {"S": {}},
            {"S": {"width": False}},
            {"S": {"width": -1}},
        ):
            with (
                self.subTest(config=config),
                self.settings(
                    PATTERN_LIBRARY={**settings.PATTERN_LIBRARY, "VIEWPORTS": config}
                ),
                self.assertRaisesMessage(ImproperlyConfigured, "VIEWPORTS"),
            ):
                self.rendered_presets()
