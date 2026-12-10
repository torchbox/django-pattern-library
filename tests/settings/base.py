import os

# Build paths inside the project like this: os.path.join(BASE_DIR, ...)

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(PROJECT_DIR)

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
STATIC_ROOT = os.path.join(os.path.dirname(BASE_DIR), "build", "static")

ROOT_URLCONF = "tests.urls"

PATTERN_LIBRARY = {
    "TEMPLATE_DIR": os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "templates"
    ),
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

TEMPLATES = [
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

# Preparation for Django 5.0 change.
USE_TZ = False

GITHUB_PAGES_EXPORT = False
