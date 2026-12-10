from contextvars import ContextVar
from copy import copy
from functools import lru_cache

active_render: ContextVar[tuple[object | None, list[str]] | None] = ContextVar(
    "pattern_library_jinja_render", default=None
)


class AncestryLoader:
    def __init__(self, loader):
        self.loader = loader

    def __getattr__(self, name):
        return getattr(self.loader, name)

    def load(self, environment, name, globals=None):
        template = self.loader.load(environment, name, globals)
        render_root = template.root_render_func

        def render(context):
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
def ancestry_environment(environment):
    # Keep Jinja's compiled-template cache between pattern renders.
    return environment.overlay(loader=AncestryLoader(environment.loader))


def render_with_ancestors(template, template_name, context, request, ancestors):
    environment = ancestry_environment(template.template.environment)
    backend_template = copy(template)
    backend_template.template = environment.get_template(template_name)
    token = active_render.set((None, ancestors))
    try:
        return backend_template.render(context, request)
    finally:
        active_render.reset(token)
