# Usage tips

The workflow of developing UI components in a pattern library can be quite different from one-off templates that are only rendered where they are used. Here are tips to make the most of it.

## Keep the pattern library in sync

One of the upsides of having the pattern library built with Django is that the HTML templates can never go out of sync – but the data can! Make sure your template context and tag overrides keep in sync with your actual templates. This can for example be part of a code review checklist.

You may also consider using the [`render_patterns` command](../reference/api.md#render_patterns) to have a baseline check the patterns don’t raise errors while rendering.

## Document your patterns

Patterns support defining a custom `name` in YAML, as well as rendering fully-fledged documentation in Markdown. Create a file next to the template to document it, ensuring the filename has a `.md` extension (e.g., `call_to_action.md`):

```markdown
This template can be used in different places. In streamfield block
or directly in a page template. To use this template pass `call_to_action` into context.

Example:

{% include "patterns/molecules/cta/call_to_action.html" with call_to_action=call_to_action %}
```

## Navigate the pattern library

The sidebar keeps your configured sections. Within a section, a folder containing a single pattern links directly to that pattern. If neighboring links share a name, their folder names distinguish them. Folders containing multiple patterns or subfolders have a disclosure button. The sidebar remembers expanded groups in this browser. Opening a pattern also expands its ancestors so you can find your place. If you override the sidebar templates, keep `data-library-root` on the navigation and `data-pattern-group` on each group to preserve its saved state.

## Test faster

One of the main points of maintaining a pattern library is to be able to work on UI components in isolation from where they are used, which is very useful when testing components – access them directly in the pattern library, rather than always having to figure out where they are used, and manually navigating to them.

You can use the pattern library’s iframe view directly to test the component without the pattern library UI, but remember that the pattern will be displayed wrapped in the base template ([`PATTERN_BASE_TEMPLATE_NAME`](../reference/api.md#pattern_base_template_name)), which isn’t always truthful to how components are used in situ.

A pattern library can also help with [automated tests](../guides/automated-tests.md).

## Content Security Policy

The library's default templates load scripts, styles and the favicon through Django static files. With same-origin static files and previews, the shell works with `Content-Security-Policy: default-src 'self'`. The resize controls set an individual CSS width property in JavaScript. [How CSP handles individual style properties](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/style-src-attr#violation_cases).

Include the appropriate origins in your policy if your own templates, Markdown, or project styles load additional resources. If your project sets `frame-ancestors`, allow the library's origin on preview responses so the browser can display them inside the shell.

For a nonce-based script policy, configure Django’s CSP middleware and
`django.template.context_processors.csp` on your template engine. The library
puts the request’s `csp_nonce` on its external script. For Django 5.2, a project
using another CSP middleware can supply the same template context variable.
Set the nonce on any scripts supplied by your own templates, including
scripts in the preview. Each HTTP response uses its own nonce. [Django’s nonce configuration](https://docs.djangoproject.com/en/6.0/howto/csp/#nonce-config).

For example, a project using `script-src 'nonce-…' 'strict-dynamic'` can
extend the shell to load an additional script:

```django
{% extends "pattern_library/base.html" %}
{% load static %}
{% block custom_extra_js %}
    <script nonce="{{ csp_nonce }}" src="{% static 'design-system/demo.js' %}"></script>
{% endblock %}
```

When a project additionally enforces Trusted Types with
`require-trusted-types-for 'script'`, the current syntax highlighter's
`innerHTML` assignment fails in Chromium and interrupts shell initialization.
[Trusted Types enforcement](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/require-trusted-types-for).

## Iterate on components

### Back-end first

Traditionally, Django development starts from models, and everything else is derived from the models’ structure. This is very natural from a back-end perspective – first define your data model, then the view(s) that reuse it, and finally templates.

We generally recommend this approach, but keep in mind that:

- With this workflow it’s natural to write templates that are heavily tied to the database structure, and as such not very reusable, and may be out of touch with visual design.
- There can be work needed later on to reconcile the data structure as defined by the back-end, with what is mandated by the designs.

To mitigate this risk, and overall make templates more reusable, take the time to massage data into basic structures that map better to visual representations.

### Front-end first

Alternatively, the pattern library makes it possible to write templates without models and views. This can be very convenient if your project’s schedule requires this kind of progression.

With this approach, keep in mind that:

- When creating the template from UI principles, there will be assumptions made about the underlying data structures to be provided by Django models. Templates will be heavily tied to their visual design (which generally uses basic data structures like lists and mappings), and may be out of touch with the models once they are created.
- There will be work to do to reconcile the data structure as defined in the UI components, with what is mandated by the models.

Here as well, to mitigate this risk, and overall make templates more reusable, take the time to massage data into basic structures that map better to visual representations.
