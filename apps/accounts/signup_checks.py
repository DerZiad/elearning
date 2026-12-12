"""AJAX checks used by the two-step sign-up form."""
from .models import Personne


def check_first_panel(request):
    erreurs = {}
    if Personne.objects.filter(email=request.POST["email"]).exists():
        erreurs["email"] = "L'adresse email est déjà existante"
    return erreurs


def check_second_panel(request):
    erreurs = {}
    if Personne.objects.filter(username=request.POST["username"]).exists():
        erreurs["username"] = "Le pseudo que vous avez entré est déjà existant"
    return erreurs
