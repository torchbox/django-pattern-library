from __future__ import annotations

from collections.abc import Iterator, MutableMapping
from contextvars import ContextVar
from copy import copy
from functools import lru_cache
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from django.http import HttpRequest
    from django.template.backends.jinja2 import Template as BackendTemplate

    from jinja2 import BaseLoader, Environment, Template
    from jinja2.runtime import Context

active_render: ContextVar[tuple[object | None, list[str]] | None] = ContextVar(
    "pattern_library_jinja_render", default=None
)


class AncestryLoader:
    """Delegate template loading while tracking inheritance separately from includes."""

    def __init__(self, loader: BaseLoader) -> None:
        self.loader = loader

    def __getattr__(self, name: str) -> object:
        return getattr(self.loader, name)

    def load(
        self,
        environment: Environment,
        name: str,
        globals: MutableMapping[str, object] | None = None,
    ) -> Template:
        """Record ancestors only while rendering the root context."""
        template = self.loader.load(environment, name, globals)
        render_root = template.root_render_func

        def render(context: Context) -> Iterator[str]:
            # Jinja passes the same Context to an extended template. Includes
            # and imports get a fresh Context, even when they inherit variables.
            trace = active_render.get()
            if trace is not None:
                root, ancestors = trace
                if root is None:
                    active_render.set((context, ancestors))
                if root is None or context is root:
                    ancestors.append(name)
            return render_root(context)

        template.root_render_func = render
        return template


@lru_cache(maxsize=8)
def ancestry_environment(environment: Environment) -> Environment:
    """Cache the loader overlay per Jinja environment."""
    if environment.loader is None:
        raise TypeError("Tracking template inheritance requires a Jinja loader")
    # Keep Jinja's compiled-template cache between pattern renders.
    return environment.overlay(
        loader=cast("BaseLoader", AncestryLoader(environment.loader))
    )


def render_with_ancestors(
    template: BackendTemplate,
    template_name: str,
    context: dict[str, object],
    request: HttpRequest | None,
    ancestors: list[str],
) -> str:
    """Render a copy so the backend template keeps its original environment."""
    environment = ancestry_environment(template.template.environment)
    backend_template = copy(template)
    backend_template.template = environment.get_template(template_name)
    token = active_render.set((None, ancestors))
    try:
        return cast(str, backend_template.render(context, request))
    finally:
        active_render.reset(token)
