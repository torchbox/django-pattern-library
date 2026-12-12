"""Smoke-test a Django-only project in the runtime dependency matrix."""

from importlib.util import find_spec

import django
from django.conf import settings
from django.template.loader import render_to_string

from tests.settings import base

if find_spec("jinja2") is not None:
    raise RuntimeError("This check needs an environment without Jinja")

settings.configure(
    INSTALLED_APPS=["pattern_library"],
    TEMPLATES=base.TEMPLATES[:1],
    SECRET_KEY=base.SECRET_KEY,
)
django.setup()

from pattern_library.monkey_utils import override_jinja_tags  # noqa: E402

if not render_to_string("patterns/pages/test_page/test_page.html"):
    raise AssertionError("Empty Django preview")

try:
    override_jinja_tags()
except ModuleNotFoundError as error:
    if "install jinja2" not in str(error):
        raise
else:
    raise AssertionError("Expected a missing Jinja dependency error")
