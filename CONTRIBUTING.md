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
