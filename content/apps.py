from django.apps import AppConfig


class ContentConfig(AppConfig):
    """Configure the content application."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "content"

    def ready(self):
        """Register video conversion signals."""
        from . import signals  # noqa: F401
