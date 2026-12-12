from django.apps import AppConfig


class LesenConfig(AppConfig):
    """Lesen (reading comprehension)."""

    name = "apps.lesen"
    label = "Lesen"  # historical label: keeps table names and migrations
    verbose_name = "Lesen"
