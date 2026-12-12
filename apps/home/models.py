from django.db import models

from apps.accounts.models import Personne


class Message(models.Model):
    """A forum post."""

    message = models.TextField()
    subject = models.TextField()
    personne = models.ForeignKey(Personne, on_delete=models.CASCADE)

    def __str__(self):
        return self.subject
