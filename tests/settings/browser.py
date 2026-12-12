"""Enable CSP profiles for the Playwright demo server only."""

from copy import deepcopy
from pathlib import Path

import django

from .production import *  # noqa: F403
from .production import MIDDLEWARE, PATTERN_LIBRARY, TEMPLATES

PATTERN_LIBRARY = {**PATTERN_LIBRARY, "CUSTOM_CSS": "csp-project.css"}
STATICFILES_DIRS = [Path(__file__).resolve().parents[1] / "csp_static"]
MIDDLEWARE = ["tests.csp.policy_middleware", *MIDDLEWARE]
TEMPLATES = deepcopy(TEMPLATES)
TEMPLATES[0]["DIRS"].insert(
    0, Path(__file__).resolve().parents[1] / "templates" / "csp_project"
)

if django.VERSION >= (6, 0):
    from django.utils.csp import CSP

    SECURE_CSP = {
        "default-src": [CSP.SELF],
        "script-src": [CSP.NONCE, CSP.STRICT_DYNAMIC],
        "style-src": [CSP.SELF, CSP.NONCE],
        "object-src": [CSP.NONE],
        "base-uri": [CSP.NONE],
        "frame-ancestors": [CSP.SELF],
    }
    for backend in TEMPLATES:
        backend["OPTIONS"].setdefault("context_processors", []).append(
            "django.template.context_processors.csp"
        )
