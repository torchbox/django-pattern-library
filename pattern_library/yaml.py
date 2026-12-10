from functools import partial, wraps
from typing import Any, Callable

from yaml.constructor import ConstructorError
from yaml.loader import FullLoader
from yaml.nodes import MappingNode, ScalarNode, SequenceNode


# Define our own yaml loader so we can register constructors on it without
# polluting the original loader from the library.
class PatternLibraryLoader(FullLoader):
    pass


def _yaml_tag_constructor(fn):
    """
    Convert the given function into a PyYAML-compatible constructor that
    correctly parses its args/kwargs.
    """

    @wraps(fn)
    def constructor(loader, node):
        args, kwargs = (), {}
        if isinstance(node, SequenceNode):
            args = loader.construct_sequence(node, deep=True)
        elif isinstance(node, MappingNode):
            kwargs = loader.construct_mapping(node, deep=True)
        elif isinstance(node, ScalarNode) and node.value:
            raise ConstructorError(
                None,
                None,
                "Custom YAML tags do not accept scalar arguments",
                node.start_mark,
            )
        return fn(*args, **kwargs)

    return constructor


def register_yaml_tag(
    fn: Callable[..., Any] | str | None = None, name: str | None = None
) -> Callable[..., Any]:
    """
    Register the given function as a custom (local) YAML tag under the given name.
    """

    if fn is None:
        return partial(register_yaml_tag, name=name)
    if isinstance(fn, str):
        if name is not None:
            raise TypeError("Supply the YAML tag name only once")
        return partial(register_yaml_tag, name=fn)

    if name is None:
        function_name = getattr(fn, "__name__", None)
        if not isinstance(function_name, str):
            raise TypeError("Supply a YAML tag name for a callable without __name__")
        name = function_name
    PatternLibraryLoader.add_constructor(f"!{name}", _yaml_tag_constructor(fn))
    return fn


def unregister_yaml_tag(name: str) -> None:
    """
    Unregister the custom tag with the given name.
    """
    # PyYAML doesn't provide an inverse operation for add_constructor(), so
    # we need to do it manually. Copy first to avoid mutating a parent loader.
    constructors = PatternLibraryLoader.yaml_constructors.copy()
    del constructors[f"!{name}"]
    PatternLibraryLoader.yaml_constructors = constructors
