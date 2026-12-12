"""AJAX checks used by the two-step sign-up form."""
from .models import Personne


def check_first_panel(request):
    erreurs = {}
    if Personne.objects.filter(email=request.POST["email"]).exists():
        erreurs["email"] = "Diese E-Mail-Adresse wird bereits verwendet"
    return erreurs


def check_second_panel(request):
    erreurs = {}
    if Personne.objects.filter(username=request.POST["username"]).exists():
        erreurs["username"] = "Dieser Benutzername ist bereits vergeben"
    return erreurs
