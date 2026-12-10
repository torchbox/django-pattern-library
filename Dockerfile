FROM python:3.15

WORKDIR /app

RUN useradd --create-home dpl && \
    mkdir -p /venv/ && \
    chown -R dpl:dpl /venv/ /app/

ENV PATH=/venv/bin:/home/dpl/.local/bin:$PATH \
    PYTHONPATH=/app/ \
    VIRTUAL_ENV=/venv/ \
    DJANGO_SETTINGS_MODULE=tests.settings.dev

USER dpl

COPY --from=ghcr.io/astral-sh/uv:0.13.12 /uv /usr/local/bin/uv
ENV UV_PROJECT_ENVIRONMENT=/venv
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-install-project

CMD django-admin runserver 0.0.0.0:8000
