from django.apps import AppConfig


class GrammarConfig(AppConfig):
    """Grammar (courses and multiple-choice exercises)."""

    name = "apps.grammar"
    label = "Grammar"  # historical label: keeps table names and migrations
    verbose_name = "Grammatik"
