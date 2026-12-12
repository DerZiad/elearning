from django.apps import AppConfig


class AuthConfig(AppConfig):
    """Accounts (sign up, sign in, password recovery)."""

    name = "apps.accounts"
    label = "Auth"  # historical label: keeps table names and migrations
    verbose_name = "Accounts"
