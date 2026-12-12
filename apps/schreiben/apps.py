from django.apps import AppConfig


class SchreibenConfig(AppConfig):
    """Schreiben (writing + peer correction)."""

    name = "apps.schreiben"
    label = "Schreiben"  # historical label: keeps table names and migrations
    verbose_name = "Schreiben"
