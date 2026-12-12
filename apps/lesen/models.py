from django.db import models

from apps.accounts.models import Personne


class Text(models.Model):
    """A reading text."""

    id = models.IntegerField(primary_key=True)
    title = models.CharField(max_length=50)
    text = models.TextField()

    def __str__(self):
        return self.title


class Ubung(models.Model):
    """A comprehension question about a text."""

    frage = models.CharField(max_length=100)
    losung = models.CharField(max_length=50)
    type = models.CharField(max_length=10)
    numtext = models.ForeignKey(Text, on_delete=models.CASCADE)

    def __str__(self):
        return self.frage


class Reponse(models.Model):
    ubung = models.ForeignKey(Ubung, on_delete=models.CASCADE)
    pers = models.ForeignKey(Personne, on_delete=models.CASCADE, related_name="perso")
    valide = models.BooleanField(default=False)


class Essai(models.Model):
    choix = models.CharField(max_length=50)
    numf = models.ForeignKey(Ubung, on_delete=models.CASCADE)

    def __str__(self):
        return self.choix
