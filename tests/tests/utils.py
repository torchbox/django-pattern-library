from django.urls import reverse as reverse

from bs4 import Tag


def select_one(root: Tag, selector: str) -> Tag:
    """Require a matching element and identify the missing selector on failure."""
    match = root.select_one(selector)
    if match is None:
        raise AssertionError(f"No element matched {selector!r}")
    return match
