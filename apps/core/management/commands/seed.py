"""Load the exercise content and create demo accounts (safe to run every start)."""
import datetime
import os

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand

from apps.accounts.models import Personne, hash_password
from apps.core import demo_data
from apps.grammar.models import Ubung


class Command(BaseCommand):
    help = "Load exercises (first run only) and create the demo learner and admin."

    def handle(self, *args, **options):
        if Ubung.objects.exists():
            self.stdout.write("Exercises already loaded, skipping.")
        else:
            call_command("loaddata", "seed_content", verbosity=0)
            self.stdout.write(self.style.SUCCESS("Loaded grammar, reading, listening and writing exercises."))

        email = os.environ.get("DEMO_USER_EMAIL", "demo@deutsch.lernen")
        password = os.environ.get("DEMO_USER_PASSWORD", "Deutsch2024!")
        if email and not Personne.objects.filter(email=email).exists():
            Personne.objects.create(
                email=email,
                password=hash_password(password),
                nom="Lernen",
                prenom="Demo",
                username=os.environ.get("DEMO_USER_USERNAME", "demo"),
                datedenaissance=datetime.date(2000, 1, 1),
                Address="Meknès, Marokko",
                Sexe="Femme",
                valid=True,
            )
            self.stdout.write(self.style.SUCCESS(f"Created demo learner {email}"))

        admin_user = os.environ.get("ADMIN_USERNAME", "admin")
        admin_password = os.environ.get("ADMIN_PASSWORD", "admin")
        User = get_user_model()
        if admin_user and not User.objects.filter(username=admin_user).exists():
            User.objects.create_superuser(admin_user, os.environ.get("ADMIN_EMAIL", "admin@deutsch.lernen"), admin_password)
            self.stdout.write(self.style.SUCCESS(f"Created admin '{admin_user}'"))

        if os.environ.get("SEED_TEST_DATA", "true").lower() in ("1", "true", "yes"):
            demo_data.load(self.stdout)
