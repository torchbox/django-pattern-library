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

Install uv, just, Node 26 (run `fnm use --install-if-missing` with `.node-version`), and the pnpm version in `package.json`.
From the repository root, run:

```sh
just install
just build
just serve
```

Open http://127.0.0.1:8000/ for the test application. Run `just watch` in a
second terminal when editing frontend assets. Vite writes `bundle.js` and `bundle.css` to the app’s static directory.

## Checks and documentation

- `just test` runs the Django suite, including Hypothesis properties, and a dry run of the static pattern export.
- `just format` applies Biome to web sources and Ruff to Python. Django templates retain their hand-written formatting.
- `just lint` runs django-upgrade, Ruff, ty, Pyright, Import Linter, Biome, Stylelint and TypeScript. The prek hooks run formatting and lint checks for changed files.
- `just test-browser` builds the assets and runs the Playwright interaction, CSP and axe accessibility tests against a local Django server. Install Chromium once as described below.
- `just docs` builds the MkDocs site in strict mode. Use `uv run mkdocs serve` to preview changes on port 8001.

Development defaults to Python 3.15. The maintainer lockfile starts at 3.11.5 to avoid legacy dependency fallbacks. The package supports Python 3.11 onwards.
CI exercises Django 5.2 with the minimum direct dependencies on Python 3.11 and current patches on 3.14, Django 6.0 on 3.12 and Django 6.1 on 3.12–3.15.
Run `just test-deps 3.11 lowest-direct` or select a release with `just test-deps 3.12 highest 'Django~=6.0.0'`.
The recipe renders a Django page without Jinja before installing the test dependencies.
Weekly jobs check Django main and run `uv audit --locked` and `pnpm audit`.
Each run resolves the requirements from `pyproject.toml` in a fresh environment. Commit updates to `uv.lock` and `pnpm-lock.yaml` with their
respective manifests.

When editing a GitHub Actions workflow, run `uv run --locked zizmor .github/workflows`.
CI supplies a read-only token for online audits. For the same checks locally, use
`GH_TOKEN="$(gh auth token)" uv run --locked zizmor .github/workflows`.

When changing GitHub Actions dependencies, run `gh actions-lock` and commit
`.github/workflows/actions.lock` with the workflows. Install the CLI extension
with `gh extension install github/gh-actions-lock`. Use `gh actions-lock --verify`
to check the pins.

### Finding implementation examples

Start with the [GitHub dependents list](https://github.com/torchbox/django-pattern-library/network/dependents). To look for additional projects in an organization, search its code for the package name and check the repository metadata. For example:

```sh
gh search code django-pattern-library --owner torchbox --limit 100 \
  --json repository --jq '.[].repository.nameWithOwner' | sort -u
gh api repos/torchbox/torchbox.com --jq '{full_name, fork, archived, default_branch}'
```

Inspect the default branch for a pattern template and its companion YAML, a tag override, or a test or story that renders a pattern. For a fork, check its upstream repository. Link the specific file or directory at the reviewed commit from the [implementation examples](docs/community/implementation-examples.md), with a short description of what readers can learn from it.

## Writing tests

There is a simple test pattern library app in the `tests/` folder. Test modules live in `tests/tests/`. Add a regression test there when fixing a bug. The templates under `tests/templates/` and `tests/jinja2/` are shared with the demo app.

Choose the entry point that exposes the behavior to a project using the library.

| When changing                                  | Where to verify it                                                                                                                                                                                                                                  |
| ---------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Context, tag overrides or template inheritance | Render a small fixture with a sidecar YAML file. For changes shared by the two engines, exercise both Django Templates and Jinja. Render a second pattern with different values in the same process to catch configuration leaking between renders. |
| Discovery, sorting or URL generation           | Use `tests/tests/test_sections.py` or `test_views.py` to check the resulting tree, display names and links. For separator changes, check the same fixture on Windows and POSIX, including the subgroup names in the export.                         |
| Static export                                  | Exercise `render_patterns` through `call_command`. Use a temporary output directory and inspect the resulting files. For failure handling, check stderr, the exit status and what happened to the other patterns in the batch.                      |
| TypeScript, CSS or navigation                  | Build the assets and serve the test app. Exercise the interaction in the library shell and check the result in the iframe where applicable. The Django test client checks response markup without executing the JavaScript.                         |
| Settings or a documented recipe                | Exercise the default and one configured example in the test app. Copy the documented example into a consuming view or template and run `just docs` for links and navigation.                                                                        |

While iterating, Django accepts a dotted module, test class or method. For example, from the repository root run:

```sh
uv run python -X dev -W error -m django test tests.tests.test_sections --settings=tests.settings.dev --pythonpath=.
```

Run `just test` for the full suite and export dry run. It also writes `htmlcov/index.html`. To see which lines of a changed module need a closer look, use `uv run coverage report --show-missing --include='*/loader_tags.py'` after the suite. When changing Django or Jinja internals, the minimum and highest dependency recipes above exercise different versions of the real loaders.

### Browser and accessibility checks

Run `just build` and `pnpm exec playwright test csp.spec.ts` on the default development Python to exercise the same-origin and Django nonce policies in the shell, previews and standalone pages. Use the shared fixture in `tests/browser/fixtures.ts` so unexpected browser errors fail the test.

Use `just build` and `just serve`. Open `/pattern/patterns/molecules/button/button.html` for the library controls and `/render-pattern/patterns/molecules/button/button.html` for the rendered component on its own. A component can appear correct even when its navigation, configuration tab or surrounding page is broken.

For a sidebar change, expand a group with the keyboard, follow a pattern, then use Back and check focus, selection and expanded state. For a viewport change, use a preset and the drag handle, and compare the displayed dimensions with the iframe's actual viewport. Repeat affected mobile controls at a narrow width. For automated accessibility scans, report the shell and the demo page separately. Include the browser, viewport, interaction and any manual keyboard or screen-reader observations in the pull request.

Install the browser after the first `just install` and again when Playwright requests a new browser revision. On Linux, add `--with-deps` to install system dependencies.

```sh
pnpm exec playwright install chromium
just test-browser
```

The browser suite starts and stops its own test server. For simultaneous runs from different worktrees choose a free port, for example `DPL_BROWSER_PORT=8766 just test-browser`. To iterate on one test, run `just build` after changing frontend sources and use `pnpm exec playwright test -g 'part of the test name'`. Failed tests retain screenshots and traces under `test-results/`. CI also generates an HTML report. CI uploads the results as the `playwright-results` artifact. Open a trace locally with `pnpm exec playwright show-trace path/to/trace.zip`.

CI runs Chromium. Review the collapsed and expanded menu snapshots when changing the navigation icon. Run `pnpm exec playwright test resilience.spec.ts --update-snapshots` to regenerate them, then inspect the image diff.

To check the static demo, start Django with `uv run django-admin runserver --settings=tests.settings.production --pythonpath=.` and use another terminal:

```sh
wget --mirror --page-requisites --no-parent --directory-prefix=build/mirror http://127.0.0.1:8000/django-pattern-library/demo/
DPL_STATIC_ROOT=build/mirror/127.0.0.1:8000 pnpm exec playwright test static.spec.ts
```

The mirror tests follow navigation links on a plain file server. A second check simulates a host adding script integrity attributes and matching CSP hashes.

For changes to the theme, run the color and contrast tests in Chromium, Firefox and WebKit. These tests exercise the built stylesheet with system light/dark preferences, project overrides and the YAML panel open. When adjusting a palette, also inspect a preview with its own project styles to check how the two documents appear together.

```sh
pnpm exec playwright install chromium firefox webkit
just build
pnpm exec playwright test --browser=all tests/browser/theme.spec.ts
```

For changes to navigation, focus or announcements, run the interaction cases in all three engines:

```sh
pnpm exec playwright test --browser=all tests/browser/accessibility.spec.ts
```

For a screen-reader smoke test, start the demo with `just serve`. Use VoiceOver with Safari or NVDA with Firefox and follow the skip link to the main landmark. On a narrow viewport, open Pattern navigation, search for a pattern and confirm you hear the result count. Navigate into the preview and check that its frame is announced. Navigate the information tabs with the arrow keys, then Tab into the selected panel and read its content. Repeat with a search that returns no results and with the sidebar collapsed. Record the assistive technology, browser and versions and which controls and announcements worked. Keep the results of this listening test separate from automated axe and keyboard checks.

### Type and import checks

The library’s browser code lives in `pattern_library/static/pattern_library/src/ts/`. Run `pnpm typecheck` to check it, the demo scripts, Playwright tests and tooling configurations in strict mode, or `pnpm typecheck --watch` while editing. Vite handles bundling separately.

Annotate production signatures and document public classes, functions and methods. When upgrading the minimum Django version, update the target in `just lint` and run django-upgrade against the tracked Python files.

Run `uv run ty check --error-on-warning` to check the library and tests. Pyright independently checks the package. Use `just verify-types` to inspect public API completeness. It exits non-zero while incomplete. Check a single changed module during development with `uv run ty check pattern_library/context_modifiers.py`. When Django and Jinja return dynamic values, narrow the type at the point where the code knows what it received. For a public decorator, preserve the callable signature through registration and exercise its supported calling forms in a runtime test.

Run `pnpm lint:biome` for formatting, import organisation and linting. Warnings fail CI. Run `pnpm exec biome check .` to see informational suggestions too. We enable all stable rules and the Playwright, test, project and types domains, plus nursery checks for unhandled and misused promises. Keep exceptions narrow. The Qwik lexical-scope check expects a different framework, tool configs require default exports and browser interactions often need sequential awaits. Stylelint handles SCSS specificity. Edit demo scripts in `tests/frontend/` and rebuild them with `just build`.

Run `uv run lint-imports` to check the dependency graph. The packaged app must be usable independently of the demo/test project. Rendering modules can be called by HTTP views and the export command and must remain independent of those entry points. Import Linter checks transitive dependencies as well as direct imports. Ruff's `I` rules handle import ordering.

### Property-based tests

Use Hypothesis when a rule should hold across a range of realistic inputs. For example, permuting the same named patterns in a section should produce the same ordered navigation links, including when two display names differ only by case. Generate distinct filenames and repeated display names, then assert against the expected ordering. Use `@example` to retain a minimized regression alongside the generated cases. Add the test under `tests/tests/` so `just test` and the dependency matrix exercise it with the normal Django runner.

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
