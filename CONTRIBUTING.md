# Contributing guidelines

This document contains information for anyone wishing to contribute to the project.

## Installation

The repo includes a test application for developing the pattern library.

First, clone the repo:

```sh
git clone git@github.com:torchbox/django-pattern-library.git
cd django-pattern-library
```

Once you have the code, there are several ways of running the project:

- [In a VS Code devcontainer](#vs-code-devcontainer)
- [In Docker, via docker-compose](#docker-compose)
- [Locally, with just](#local-development)

### VS Code devcontainer

For users of Docker and VS Code, there is a [devcontainer](https://code.visualstudio.com/docs/remote/containers) setup included in the repository
that will automatically install the Python dependencies and start the frontend tooling.

Once the container is built, open a terminal with VS Code and run `django-admin runserver` and click the URL (normally http://127.0.0.1:8000/) to open the app in your browser. The root URL opens the demo app.

### `docker-compose`

First [install Docker and docker-compose](https://docs.docker.com/compose/install/), and make sure Docker is started. Then:

```sh
# Bring up the web container and run the front-end tooling in watch mode:
docker-compose up
# Run the development server:
docker-compose exec web django-admin runserver 0.0.0.0:8000
```

Once the server is started, the pattern library will be available at `http://localhost:8000/`.

### Local development

Install uv, just, Node 26 (or run `nvm install`), and the pnpm version in `package.json`.
From the repository root, run:

```sh
just install
just build
just serve
```

Open http://127.0.0.1:8000/ for the test application. Run `just watch` in a
second terminal when editing frontend assets. Vite writes `bundle.js` and `bundle.css` to the app’s static directory.

## Checks and documentation

- `just test` runs the Django test suite and a dry run of the static pattern export.
- `just format` applies Biome to web sources and Ruff to Python. Django templates retain their hand-written formatting.
- `just lint` checks formatting, Python lint rules and stylesheet rules. Setup installs prek hooks for changed files. Use `uv run prek run --all-files` to check the whole repository.
- `just docs` builds the MkDocs site in strict mode. Use `uv run mkdocs serve` to preview changes on port 8001.

Development defaults to Python 3.15. CI tests the minimum direct runtime dependencies on Python 3.11 and the
latest compatible dependencies on Python 3.12–3.15. Reproduce either resolution
with `just test-deps 3.11 lowest-direct` or `just test-deps 3.15 highest`.
Each run resolves the requirements from `pyproject.toml` in a fresh environment. Commit updates to `uv.lock` and `pnpm-lock.yaml` with their
respective manifests.

When changing GitHub Actions dependencies, run `gh actions-lock` and commit
`.github/workflows/actions.lock` with the workflows. Install the CLI extension
with `gh extension install github/gh-actions-lock`. Use `gh actions-lock --verify`
to check the pins.

## Writing tests

There is a simple test pattern library app in the `tests/` folder. Test modules live in `tests/tests/`. Add a regression test there when fixing a bug. The templates under `tests/templates/` and `tests/jinja2/` are shared with the demo app.

Choose the entry point that exposes the behavior to a project using the library.

| When changing                                  | Where to verify it                                                                                                                                                                                                                                  |
| ---------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Context, tag overrides or template inheritance | Render a small fixture with a sidecar YAML file. For changes shared by the two engines, exercise both Django Templates and Jinja. Render a second pattern with different values in the same process to catch configuration leaking between renders. |
| Discovery, sorting or URL generation           | Use `tests/tests/test_sections.py` or `test_views.py` to check the resulting tree, display names and links. For separator changes, check the same fixture on Windows and POSIX, including the subgroup names in the export.                         |
| Static export                                  | Exercise `render_patterns` through `call_command`. Use a temporary output directory and inspect the resulting files. For failure handling, check stderr, the exit status and what happened to the other patterns in the batch.                      |
| JavaScript, CSS or navigation                  | Build the assets and serve the test app. Exercise the interaction in the library shell and check the result in the iframe where applicable. The Django test client checks response markup without executing the JavaScript.                         |
| Settings or a documented recipe                | Exercise the default and one configured example in the test app. Copy the documented example into a consuming view or template and run `just docs` for links and navigation.                                                                        |

While iterating, Django accepts a dotted module, test class or method. For example, from the repository root run:

```sh
uv run python -X dev -W error -m django test tests.tests.test_sections --settings=tests.settings.dev --pythonpath=.
```

Run `just test` for the full suite and export dry run. It also writes `htmlcov/index.html`. To see which lines of a changed module need a closer look, use `uv run coverage report --show-missing --include='*/loader_tags.py'` after the suite. When changing Django or Jinja internals, the minimum and highest dependency recipes above exercise different versions of the real loaders.

### Browser and accessibility checks

Use `just build` and `just serve`. Open `/pattern/patterns/molecules/button/button.html` for the library controls and `/render-pattern/patterns/molecules/button/button.html` for the rendered component on its own. A component can appear correct even when its navigation, configuration tab or surrounding page is broken.

For a sidebar change, expand a group with the keyboard, follow a pattern, then use Back and check focus, selection and expanded state. For a viewport change, use a preset and the drag handle, and compare the displayed dimensions with the iframe's actual viewport. Repeat affected mobile controls at a narrow width. For automated accessibility scans, report the shell and the demo page separately. Include the browser, viewport, interaction and any manual keyboard or screen-reader observations in the pull request.

Playwright can replay these steps locally. With the demo server running, this optional smoke check opens a detail page, selects a tab and verifies that its source panel is visible:

```sh
uv run --locked --with playwright playwright install chromium --only-shell
uv run --locked --with playwright python - <<'PY'
from playwright.sync_api import expect, sync_playwright

with sync_playwright() as playwright:
    browser = playwright.chromium.launch()
    page = browser.new_page()
    page.goto("http://127.0.0.1:8000/pattern/patterns/molecules/button/button.html")
    page.get_by_role("link", name="Template source").click()
    expect(page.locator("#tab-3")).to_be_visible()
    browser.close()
PY
```

### Exploring types, imports and generated test cases

These are optional local checks. The repository's required checks are listed above.

- **Type checking.** After `uv sync --locked`, run `uvx ty check --python .venv pattern_library`. For a focused change, replace the package path with the module path and compare diagnostics on the base and feature branches with the same ty version. Useful starting points are optional context modifiers, template configuration and the interfaces between a renderer and its callers.
- **Imports.** Ruff's `I` rules already check import order. When proposing a dependency between modules, keep the reusable rendering code callable by both HTTP views and the export command. An Import Linter contract can verify this direction and catch an indirect dependency on a view, URLconf or test fixture.
- **Property-based tests.** Use Hypothesis when many valid inputs should satisfy one rule. For example, permuting the same named patterns in a section should yield the same ordered navigation links, including when two display names differ only by case. Generate distinct filenames and repeat display names, then check the ordered result. Keep a minimized real failure as an explicit regression example. A local experiment can use `uv run --locked --with hypothesis python path/to/experiment.py`.

## Code review

Create a pull request with your changes so that it can be code reviewed by a maintainer. Ensure that you give a summary with the purpose of the change and any steps that the reviewer needs to take to test your work. Please make sure to provide unit tests for your work.

## Releasing a new version

On the `main` branch:

1. Run `uv version <version>` to update the package version and lockfile.
2. Update the CHANGELOG
3. Commit and tag the release:

   ```sh
   git commit -m "Updates for version 0.1.14"
   git tag -a v0.1.14 -m "Release version v0.1.14"
   git push --tags
   ```
4. Check that your working copy is clean by running:

   ```sh
   git clean -dxn -e __pycache__
   ```

   Any files returned by this command should be removed before continuing to prevent them being included in the build.
5. Run `pnpm install --frozen-lockfile` and `just package`. This rebuilds the production assets before creating the wheel and source distribution.

6. Test the newly-built package:
   Find the file ending in `.whl` in the `dist` directory
   Copy it to a test local build.
   Run this to install it on the test build:

   ```sh
   pip install django_pattern_library-0.2.6-py3-none-any.whl
   ```

   Verify that the pattern library is working as you expect it to on your local build.

7. Upload the latest version to PyPI (requires credentials, ask someone named in the [maintainers listed on PyPI](https://pypi.org/project/django-pattern-library/)): `uv publish`
