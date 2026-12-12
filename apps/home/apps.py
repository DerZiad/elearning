from django.apps import AppConfig


class HomeConfig(AppConfig):
    """Home (landing, dashboard, forum, profile)."""

    name = "apps.home"
    label = "Home"  # historical label: keeps table names and migrations
    verbose_name = "Startseite"
