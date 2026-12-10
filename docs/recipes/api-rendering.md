# API rendering

For additional flexibility, django-pattern-library supports rendering patterns via an API endpoint.
This can be useful when implementing a custom UI while still using the pattern library’s Django rendering features.

The API endpoint is available at `api/v1/render-pattern`. It accepts POST requests with a JSON payload containing the following fields:

- `template_name` – the path of the template to render
- `config` – the configuration for the template, with the same data structure as the configuration files (`context` and `tags`).

Here is an example, with curl:

```bash
echo '{"template_name": "patterns/molecules/button/button.html", "config": {"context": {"target_page": {"title": "API"}}, "tags": {"pageurl":{"target_page":{"raw": "/hello-api"}}}}}' | curl -d @- http://localhost:8000/api/v1/render-pattern
```

The response will be the pattern’s rendered HTML:

```html
<a href="/hello-api" class="button"> API </a>
```

Note compared to iframe rendering, this API always renders the pattern’s HTML standalone, never within a base template.

## List available patterns

Send a GET request to `api/v1/patterns` under your pattern library URL prefix.
The response follows the configured folder hierarchy and uses the sidebar’s display names and ordering. Each pattern includes its YAML `status` as a string, or `null` when unset.
Each group contains its own `groups` and `patterns` arrays. A pattern’s
`template_name` is its identifier for the rendering API. The `url` and
`render_url` paths open its UI and rendered preview respectively.

For example, a library mounted at `/design/` with one nested pattern returns:

```json
{
  "groups": [
    {
      "name": "Components",
      "groups": [
        {
          "name": "buttons",
          "groups": [],
          "patterns": [
            {
              "template_name": "patterns/components/buttons/primary.html",
              "name": "Primary button",
              "status": "In review",
              "url": "/design/pattern/patterns/components/buttons/primary.html",
              "render_url": "/design/render-pattern/patterns/components/buttons/primary.html"
            }
          ]
        }
      ],
      "patterns": []
    }
  ],
  "patterns": []
}
```

An empty library returns two empty arrays. Apply your project's access restrictions
to the entire pattern library URL prefix, including the listing and rendering endpoints.
