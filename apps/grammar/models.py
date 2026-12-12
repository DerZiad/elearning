from django.db import models

from apps.accounts.models import Personne


class Ubung(models.Model):
    """A multiple-choice grammar question.

    ``type`` selects the exercise family: ``frage`` (Fragewörter),
    ``gegen`` (Gegenteile), ``ba`` (bestimmte Artikel), ``ua`` (unbestimmte Artikel).
    """

    frage = models.CharField(max_length=200)
    losung = models.CharField(max_length=200)
    type = models.CharField(max_length=200)

    def __str__(self):
        return self.frage


class Reponse(models.Model):
    """Marks a question as answered by a learner."""

    ubung = models.ForeignKey(Ubung, on_delete=models.CASCADE)
    pers = models.ForeignKey(Personne, on_delete=models.CASCADE, related_name="pers")
    valide = models.BooleanField(default=False)


class Essai(models.Model):
    """A wrong choice offered next to the right answer."""

    choix = models.CharField(max_length=15)
    numf = models.ForeignKey(Ubung, on_delete=models.CASCADE)

    def __str__(self):
        return self.choix
