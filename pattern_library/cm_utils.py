import inspect
from collections.abc import Callable, Iterator
from importlib import import_module
from types import ModuleType
from typing import cast

from django.apps import apps
from django.utils.module_loading import module_has_submodule


def get_app_modules() -> Iterator[tuple[str, ModuleType]]:
    """
    Generator function that yields a module object for each installed app
    yields tuples of (app_name, module)
    """
    for app in apps.get_app_configs():
        yield cast(str, app.name), cast(ModuleType, app.module)


def get_app_submodules(submodule_name: str) -> Iterator[tuple[str, ModuleType]]:
    """
    Searches each app module for the specified submodule
    yields tuples of (app_name, module)
    """
    for name, module in get_app_modules():
        if module_has_submodule(module, submodule_name):
            yield name, import_module(f"{name}.{submodule_name}")


def accepts_kwarg(func: Callable, kwarg: str) -> bool:
    """
    Returns a boolean indicating whether the callable  ``func`` has
    a signature that accepts the keyword argument ``kwarg``.
    """
    signature = inspect.signature(func)
    try:
        signature.bind_partial(**{kwarg: None})
    except TypeError:
        return False
    return True
