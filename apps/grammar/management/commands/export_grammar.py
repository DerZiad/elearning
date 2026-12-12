"""Export grammar questions as a Python seed script (was the /Grammar/register view)."""
from django.core.management.base import BaseCommand

from apps.grammar.models import Essai, Ubung


class Command(BaseCommand):
    help = "Write every grammar question and its choices to a Python seed script."

    def add_arguments(self, parser):
        parser.add_argument("--output", default="grammar_seed.py")

    def handle(self, *args, **options):
        lines = ["from apps.grammar.models import Essai, Ubung", ""]
        for i, ubung in enumerate(Ubung.objects.all(), start=1):
            lines.append(f"ubung{i} = Ubung.objects.create(frage={ubung.frage!r}, losung={ubung.losung!r}, type={ubung.type!r})")
            for essai in Essai.objects.filter(numf=ubung):
                lines.append(f"Essai.objects.create(choix={essai.choix!r}, numf=ubung{i})")
        with open(options["output"], "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")
        self.stdout.write(self.style.SUCCESS(f"Wrote {options['output']}"))
