default:
    @just --list

install:
    uv sync --locked
    pnpm install --frozen-lockfile
    uv run prek install

build:
    pnpm build

watch:
    pnpm start

serve:
    uv run django-admin runserver --settings=tests.settings.dev --pythonpath=.

test:
    uv run python -X dev -W error runtests.py
    uv run django-admin render_patterns --settings=tests.settings.dev --pythonpath=. --dry-run

lint:
    uv run ruff check .
    uv run ruff format --check .
    pnpm lint

format:
    uv run ruff format .
    pnpm format

docs:
    uv run mkdocs build --strict

package: build
    uv build
