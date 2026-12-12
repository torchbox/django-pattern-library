class PatternLibraryException(Exception):
    """Base error for pattern discovery and rendering."""


class TemplateIsNotPattern(PatternLibraryException):
    """The requested template is outside the configured pattern sections."""


class PatternLibraryEmpty(PatternLibraryException):
    """No pattern can be selected for the library index."""
