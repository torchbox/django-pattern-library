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
    uv run just _test-suite

test-browser: build
    pnpm test:browser

_test-suite:
    python -X dev -W error runtests.py
    python -m django render_patterns --settings=tests.settings.dev --pythonpath=. --dry-run

# Resolve the published runtime requirements in a fresh environment.
[positional-arguments]
test-deps python resolution django="Django":
    #!/usr/bin/env bash
    set -euo pipefail
    workdir=$(mktemp -d)
    trap 'rm -rf "$workdir"' EXIT
    export VIRTUAL_ENV="$workdir/venv"
    uv venv --python "$1" "$VIRTUAL_ENV"
    if [[ "$2" == lowest-direct ]]; then
        # Markdown 3.1 imports pkg_resources, which newer setuptools deprecates or removes.
        echo 'setuptools<67.5' > "$workdir/constraints.txt"
        export UV_CONSTRAINT="$workdir/constraints.txt"
    fi
    uv pip install --resolution "$2" -r pyproject.toml "$3"
    # Exercise the application before installing the optional Jinja backend.
    "$VIRTUAL_ENV/bin/python" -X dev -W error -m tests.without_jinja
    uv pip install --group test
    PATH="$VIRTUAL_ENV/bin:$PATH" just _test-suite

lint:
    git ls-files -z '*.py' | xargs -0 uv run django-upgrade --target-version 5.2 --check
    uv run ruff check .
    uv run ruff format --check .
    uv run ty check --error-on-warning
    uv run pyright
    uv run lint-imports
    pnpm lint

format:
    uv run ruff format .
    pnpm format

verify-types:
    uv run pyright --verifytypes pattern_library --ignoreexternal

docs:
    uv run mkdocs build --strict

package: build
    uv build
