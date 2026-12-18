from django.apps import AppConfig


class CoreConfig(AppConfig):
    name = "core"
    verbose_name = "Core"

    def ready(self):
        # Registers the OpenAPI description of SessionAuth with drf-spectacular.
        from core import schema  # noqa: F401
