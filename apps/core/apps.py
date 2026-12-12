from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Shared helpers: session handling, progress counters, e-mail, seeding."""

    name = "apps.core"
    label = "core"
