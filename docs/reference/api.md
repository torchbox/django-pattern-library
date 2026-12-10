# API and settings

## YAML structure

YAML isn’t everyone’s favorite markup language, but it has the advantage of being very lean, mapping well to both JSON and Python data structures, and supporting comments.

Here is what you need to know:

- Use `.yaml` or `.yml` as the file extension for pattern configuration files. If both are present, the `.yaml` file takes precedence.
- Use Mappings in place of Python Dictionaries.
- Use Sequences in place of Python lists (or iterables like QuerySets).
- The pattern library uses [PyYAML](https://pyyaml.org/wiki/PyYAMLDocumentation) in particular

Here is an example in practice:

```yaml
name: Test
status: In review
# Nested structure, dependent on template.
context:
  quote: What is love?
  attribution: Haddaway
  my_list:
    - 1
    - 2
    - 3
# Mapping from tag names to tag overrides.
# Currently unsupported for Jinja templates.
tags:
  error_tag:
    include:
      template_name: 'non-patterns/include.html'
```

The optional `status` string appears in the sidebar and above the pattern preview. Use labels that match your project’s workflow, such as `In review` or `Signed off`. Omit the key for patterns without a status.

## Templates

### `pattern_library_rendered_pattern`

`pattern_library_rendered_pattern` is required in the template defined as [`PATTERN_BASE_TEMPLATE_NAME`](#pattern_base_template_name). This gets replaced by the rendered pattern’s HTML when displaying patterns in the library.

```django
<body>
  {% block content %}{{ pattern_library_rendered_pattern }}{% endblock %}
</body>
```

### `is_pattern_library`

`is_pattern_library` is available in the template context of each pattern, and is `True` if the pattern is being rendered in the pattern library.

```django
{% if not is_pattern_library %}
    {% get_hub_menu page as menu %}
{% endif %}

<a class="hub-menu__link href="{{ menu.parent.url }}">
    {{ menu.parent.get_menu_title }}
</a>
```

## Settings

See [Getting started](../getting-started.md) for more guided information.

### `PATTERN_LIBRARY`

All settings should be set as keys of the `PATTERN_LIBRARY` object.

```python
PATTERN_LIBRARY = {
    # […]
}
```

### `VIEWPORTS`

Set the preview widths in pixels. Presets appear in the order given. The defaults are S (320), M (768) and L (1024).

```python
PATTERN_LIBRARY = {
    "VIEWPORTS": {"Phone": {"width": 375}, "Tablet": {"width": 820}},
}
```

Each label must be a non-empty string and each width a positive integer. The library adds a **Full** button after the presets to restore the available width. Its label is reserved. Set `"VIEWPORTS": {}` to show only **Full**.

### `SITE_TITLE`

Sets the pattern library’s page title and header text. Defaults to `"Django Pattern Library"`.

### `CUSTOM_CSS`

Set a static file path, or a list or tuple of paths, to style the pattern library interface.
Django resolves each path with its static file storage. The default is `None`.
The base template loads the stylesheets in the given order after the bundled CSS and before the `custom_extra_css` block.

```python
PATTERN_LIBRARY = {
    "SITE_TITLE": "Project design system",
    "CUSTOM_CSS": ["css/brand.css", "css/pattern-library.css"],
}
```

The interface follows the user's light or dark color preference. The preview iframe loads the pattern's own stylesheets. A project stylesheet can set these CSS custom properties on `:root` to brand the library.

| Properties                               | Where they apply                                           |
| ---------------------------------------- | ---------------------------------------------------------- |
| `--color-primary`, `--color-on-primary`  | Header and selected tab background and text                |
| `--color-surface`, `--color-surface-alt` | Main area, sidebar, controls and documentation backgrounds |
| `--color-text`, `--color-muted`          | Body text, control labels and secondary text               |
| `--color-link`, `--color-border`         | Links and control outlines                                 |
| `--family-primary`                       | Interface font stack                                       |

For example, give your library a branded header and tabs in both schemes:

```css
:root {
  --color-primary: #35446e;
  --color-on-primary: #fff;
  --family-primary: Georgia, serif;
}

@media (prefers-color-scheme: dark) {
  :root {
    --color-primary: #c2d4ff;
    --color-on-primary: #192340;
  }
}
```

Choose the primary and on-primary colors together. Check text contrast on the header, selected tab and sidebar links in both schemes. Aim for at least 4.5:1 for regular text and 3:1 for control boundaries against their adjoining colors. See [text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html).

### `SECTIONS`

`SECTIONS` controls the groups of templates that appear in the navigation.
The keys are the group titles and the values are lists of template name prefixes that will be searched to populate the groups. The pattern library searches for templates both in [`DIRS`](https://docs.djangoproject.com/en/3.2/ref/settings/#dirs) directories for template engines, and in the `templates` subdirectory inside each installed application if using [`APP_DIRS`](https://docs.djangoproject.com/en/3.2/ref/settings/#app-dirs).

You can use this to create basic two-folder "includes and pages" hierarchies:

```python
PATTERN_LIBRARY = {
    "SECTIONS": (
        ("components", ["patterns/components"]),
        ("pages", ["patterns/pages"]),
    ),
}
```

Or more detailed structures following [Atomic Design](https://atomicdesign.bradfrost.com/):

```python
PATTERN_LIBRARY = {
    "SECTIONS": (
        ("atoms", ["patterns/atoms"]),
        ("molecules", ["patterns/molecules"]),
        ("organisms", ["patterns/organisms"]),
        ("templates", ["patterns/templates"]),
        ("pages", ["patterns/pages"]),
    ),
}
```

### `TEMPLATE_SUFFIX`

Defaults to `.html`. Only set this if your templates use another file extension.

```python
PATTERN_LIBRARY = {
    "TEMPLATE_SUFFIX": ".dj",
}
```

### `PATTERN_BASE_TEMPLATE_NAME`

`PATTERN_BASE_TEMPLATE_NAME` is the template that fragments will be wrapped with.
It should include any required CSS and JS, and output [`pattern_library_rendered_pattern`](#pattern_library_rendered_pattern) from context.

```python
PATTERN_LIBRARY = {
    "PATTERN_BASE_TEMPLATE_NAME": "patterns/base.html",
}
```

### `BASE_TEMPLATE_NAMES`

Any template in `BASE_TEMPLATE_NAMES` or any template that extends a template in `BASE_TEMPLATE_NAMES` is a "page" and will be rendered as-is without being wrapped.

```python
PATTERN_LIBRARY = {
    "BASE_TEMPLATE_NAMES": ["patterns/base_page.html"],
}
```

## `monkey_utils`

### `override_tag`

This function tells the pattern library which Django Templates tags to override, and optionally supports providing a default value. See [Overriding template tags](../guides/overriding-template-tags.md) for more information.

```python
from pattern_library.monkey_utils import override_tag

override_tag(register, 'a_tag_name', default_html="https://example.com/")
```

### `override_jinja_tags`

🚧 Experimental. Optionally override `extends` and `include` in Jinja templates, so context for partials can be defined once and reused everywhere. See [Overriding template tags](../guides/overriding-template-tags.md). Call this in your Django settings file or at the top level of the file defining your Jinja environment.

```python
from pattern_library.monkey_utils import override_jinja_tags

override_jinja_tags()
```

## `register_context_modifier`

This decorator makes it possible to override or create additional context data with Django / Python code, rather than being limited to YAML. It has to be called from within a `pattern_contexts` module, which can be at the root of any Django app. See [Modifying template contexts with Python](../guides/defining-template-context.md#modifying-template-contexts-with-python) for more information.

```python
# myproject/core/pattern_contexts.py

from pattern_library import register_context_modifier
from myproject.core.forms import SearchForm, SignupForm

@register_context_modifier
def add_common_forms(context, request):
    if 'search_form' not in context:
        context["search_form"] = SearchForm()
```

## Commands

### `render_patterns`

Renders all django-pattern-library patterns to HTML files, in a directory
structure. This can be useful for [automated tests](../guides/automated-tests.md).

Usage:

```sh
# Render all patterns to the default directory.
./manage.py render_patterns
# Render patterns without outputting files.
./manage.py render_patterns --dry-run
# Render all patterns, with fragment patterns wrapped in the base template.
./manage.py render_patterns --wrap-fragments
# Render patterns to a specific directory.
./manage.py render_patterns --output ./my/path/relative/to/cwd
# Render patterns to stdout.
./manage.py render_patterns --dry-run --verbosity 2
# View all options
./manage.py render_patterns --help
```

By default patterns will be saved in a `dpl-rendered-patterns` folder. Make sure to add this to your `.gitignore` and other ignore files, or customize the output directory with `--output`.
