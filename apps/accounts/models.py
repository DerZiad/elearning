import hashlib

from django.db import models


def hash_password(password):
    """Passwords are stored as MD5 hex digests (kept for compatibility)."""
    return hashlib.md5(password.encode()).hexdigest()


class Personne(models.Model):
    email = models.EmailField(max_length=30)
    password = models.CharField(max_length=80)

    nom = models.CharField(max_length=20)
    prenom = models.CharField(max_length=20)
    datedenaissance = models.DateField()
    username = models.CharField(max_length=18)
    Address = models.CharField(max_length=80, default="Maroc/Meknes/Umi")
    Sexe = models.CharField(max_length=5, default="Femme")
    photo = models.ImageField(upload_to="pictures/", max_length=255, default="pictures/user_200_200.jpg")
    valid = models.BooleanField(default=False)
    # Success counters
    succes_lesen = models.IntegerField(default=0)
    succes_horen = models.IntegerField(default=0)
    succes_grammar = models.IntegerField(default=0)
    datecreationaccount = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.username

    @property
    def total_success(self):
        return self.succes_lesen + self.succes_horen + self.succes_grammar
