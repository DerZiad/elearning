from django.apps import AppConfig


class HorenConfig(AppConfig):
    """Hören (listening model tests)."""

    name = "apps.horen"
    label = "Horen"  # historical label: keeps table names and migrations
    verbose_name = "Hören"
