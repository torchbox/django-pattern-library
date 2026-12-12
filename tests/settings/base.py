from pathlib import Path
from typing import TypedDict

PROJECT_DIR = Path(__file__).resolve().parent
BASE_DIR = PROJECT_DIR.parent

SECRET_KEY = "foobar"

DEBUG = True

ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.staticfiles",
    "pattern_library",
    "tests",
]

STATIC_URL = "/static/"

# The app finder serves the demo fixtures from tests/static.
STATIC_ROOT = BASE_DIR.parent / "build" / "static"

ROOT_URLCONF = "tests.urls"

PATTERN_LIBRARY = {
    "TEMPLATE_DIR": PROJECT_DIR / "templates",
    "BASE_TEMPLATE_NAMES": [
        "patterns/base_page.html",
        "patterns_jinja/base_page_jinja.html",
    ],
    "SECTIONS": [
        ("atoms", ["patterns/atoms"]),
        ("molecules", ["patterns/molecules"]),
        ("pages", ["patterns/pages"]),
        ("jinja", ["patterns_jinja/components"]),
        ("jinja pages", ["patterns_jinja/pages"]),
    ],
}


class _TemplateOptions(TypedDict, total=False):
    context_processors: list[str]
    builtins: list[str]
    environment: str
    extensions: list[str]


class _TemplateBackend(TypedDict):
    BACKEND: str
    DIRS: list[str]
    APP_DIRS: bool
    OPTIONS: _TemplateOptions


TEMPLATES: list[_TemplateBackend] = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            "tests/templates",
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.contrib.auth.context_processors.auth",
                "django.template.context_processors.debug",
                "django.template.context_processors.i18n",
                "django.template.context_processors.media",
                "django.template.context_processors.static",
                "django.template.context_processors.tz",
                "django.contrib.messages.context_processors.messages",
            ],
            "builtins": ["pattern_library.loader_tags"],
        },
    },
    {
        "BACKEND": "django.template.backends.jinja2.Jinja2",
        "DIRS": [
            "tests/jinja2",
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "environment": "tests.jinja2.environment",
            "extensions": [
                "jinja2.ext.do",
                "jinja2.ext.i18n",
                "jinja2.ext.loopcontrols",
            ],
        },
    },
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

USE_TZ = False

GITHUB_PAGES_EXPORT = False
