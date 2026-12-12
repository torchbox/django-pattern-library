from django.apps import AppConfig


class PatternLibraryAppConfig(AppConfig):
    name = "pattern_library"
    # Django permits replacing the inherited cached property with a field path.
    default_auto_field = "django.db.models.AutoField"  # pyright: ignore[reportAssignmentType]
