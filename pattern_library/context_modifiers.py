from collections import defaultdict
from collections.abc import Callable
from operator import attrgetter
from typing import ParamSpec, TypeVar, overload

from django.core.exceptions import ImproperlyConfigured

from .cm_utils import accepts_kwarg, get_app_submodules

GENERIC_CM_KEY = "__generic__"
ORDER_ATTR_NAME = "__cm_order"

__all__ = ["ContextModifierRegistry", "register_context_modifier"]


_P = ParamSpec("_P")
_R = TypeVar("_R")


class ContextModifierRegistry(defaultdict[str, list[Callable[..., object]]]):
    """Store generic and template-specific context modifiers in execution order."""

    def __init__(self) -> None:
        super().__init__(list)
        self.searched_for_modifiers = False

    def search_for_modifiers(self) -> None:
        """Load the pattern_contexts modules in installed apps once."""
        if not self.searched_for_modifiers:
            list(get_app_submodules("pattern_contexts"))
            self.searched_for_modifiers = True

    def register(
        self, func: Callable[_P, _R], template: str | None = None, order: int = 0
    ) -> Callable[_P, _R]:
        """Adds a context modifier to the registry."""
        if not callable(func):
            raise ImproperlyConfigured(
                f"Context modifiers must be callables. {func} is a {type(func).__name__}."
            )
        if not accepts_kwarg(func, "context"):
            raise ImproperlyConfigured(
                f"Context modifiers must accept a 'context' keyword argument. {func} does not."
            )
        if not accepts_kwarg(func, "request"):
            raise ImproperlyConfigured(
                f"Context modifiers must accept a 'request' keyword argument. {func} does not."
            )

        key = template or GENERIC_CM_KEY
        if func not in self[key]:
            setattr(func, ORDER_ATTR_NAME, order)
            self[key].append(func)
            self[key].sort(key=attrgetter(ORDER_ATTR_NAME))

        return func

    @overload
    def register_decorator(
        self, func: Callable[_P, _R], *, template: str | None = None, order: int = 0
    ) -> Callable[_P, _R]: ...
    @overload
    def register_decorator(
        self, func: None = None, *, template: str | None = None, order: int = 0
    ) -> Callable[[Callable[_P, _R]], Callable[_P, _R]]: ...

    def register_decorator(
        self,
        func: Callable[_P, _R] | None = None,
        *,
        template: str | None = None,
        order: int = 0,
    ) -> Callable[_P, _R] | Callable[[Callable[_P, _R]], Callable[_P, _R]]:
        """Register a modifier directly or return a decorator for a specific template."""
        if func is None:
            return lambda modifier: self.register(
                modifier, template=template, order=order
            )
        return self.register(func, template=template, order=order)

    def get_for_template(self, template: str) -> list[Callable[..., object]]:
        """Merge generic and template-specific modifiers in execution order."""
        self.search_for_modifiers()
        modifiers = self[GENERIC_CM_KEY] + self[template]
        return sorted(modifiers, key=attrgetter(ORDER_ATTR_NAME))


registry = ContextModifierRegistry()
register_context_modifier = registry.register_decorator
