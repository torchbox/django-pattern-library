from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, TypeVar, cast, overload

from yaml.constructor import ConstructorError
from yaml.loader import FullLoader
from yaml.nodes import MappingNode, Node, ScalarNode, SequenceNode


# Define our own yaml loader so we can register constructors on it without
# polluting the original loader from the library.
class PatternLibraryLoader(FullLoader):
    """Keep project tag constructors separate from the global YAML loader."""


def _yaml_tag_constructor(
    fn: Callable[..., object],
) -> Callable[[PatternLibraryLoader, Node], object]:
    """
    Convert the given function into a PyYAML-compatible constructor that
    correctly parses its args/kwargs.
    """

    @wraps(fn)
    def constructor(loader: PatternLibraryLoader, node: Node) -> object:
        args: list[object] = []
        kwargs: dict[str, object] = {}
        if isinstance(node, SequenceNode):
            args = cast(list[object], loader.construct_sequence(node, deep=True))
        elif isinstance(node, MappingNode):
            kwargs = cast(dict[str, object], loader.construct_mapping(node, deep=True))
        elif isinstance(node, ScalarNode) and node.value:
            raise ConstructorError(
                None,
                None,
                "Custom YAML tags do not accept scalar arguments",
                node.start_mark,
            )
        return fn(*args, **kwargs)

    return constructor


_P = ParamSpec("_P")
_R = TypeVar("_R")


@overload
def register_yaml_tag(
    fn: Callable[_P, _R], name: str | None = None
) -> Callable[_P, _R]: ...
@overload
def register_yaml_tag(
    fn: str | None = None, name: str | None = None
) -> Callable[[Callable[_P, _R]], Callable[_P, _R]]: ...


def register_yaml_tag(
    fn: Callable[_P, _R] | str | None = None, name: str | None = None
) -> Callable[_P, _R] | Callable[[Callable[_P, _R]], Callable[_P, _R]]:
    """Register the given function as a custom (local) YAML tag under the given name."""
    if fn is None or isinstance(fn, str):
        if fn is not None and name is not None:
            raise TypeError("Supply the YAML tag name only once")
        tag_name = fn if isinstance(fn, str) else name
        return lambda function: register_yaml_tag(function, name=tag_name)

    if name is None:
        function_name = getattr(fn, "__name__", None)
        if not isinstance(function_name, str):
            raise TypeError("Supply a YAML tag name for a callable without __name__")
        name = function_name
    PatternLibraryLoader.add_constructor(f"!{name}", _yaml_tag_constructor(fn))
    return fn


def unregister_yaml_tag(name: str) -> None:
    """Unregister the custom tag with the given name."""
    # PyYAML doesn't provide an inverse operation for add_constructor(), so
    # we need to do it manually. Copy first to avoid mutating a parent loader.
    constructors = PatternLibraryLoader.yaml_constructors.copy()
    del constructors[f"!{name}"]
    PatternLibraryLoader.yaml_constructors = constructors
