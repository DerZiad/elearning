"""Session-based login used across the platform.

The project keeps its original approach: a learner is "logged in" when
``request.session['username']`` holds the username of a validated Personne.
"""
from apps.accounts.models import Personne


class NotLoggedIn(IndexError):
    """Raised when no validated learner is attached to the session.

    Subclasses IndexError because the original code signalled this case with
    IndexError and the views still catch it the same way.
    """


def check_session(request):
    """Raise NotLoggedIn unless the session belongs to a validated learner."""
    try:
        username = request.session["username"]
        personne = Personne.objects.get(username=username)
    except (KeyError, Personne.DoesNotExist) as exc:
        raise NotLoggedIn from exc
    if not personne.valid:
        raise NotLoggedIn
    return personne


def has_session(request):
    user = request.session.get("username")
    return bool(user)


def current_personne(request):
    return Personne.objects.get(username=request.session["username"])


def store_in_session(request, user):
    """Copy the learner's profile into the session (was ``converttodata``)."""
    attributs = request.session
    attributs["nom"] = user.nom
    attributs["prenom"] = str(user.prenom)
    birthday = user.datedenaissance
    attributs["datedenaissance"] = f"{birthday.day}-{birthday.month}-{birthday.year}"
    attributs["username"] = user.username
    attributs["sexe"] = str(user.Sexe)
    attributs["address"] = str(user.Address)
    attributs["email"] = str(user.email)
    attributs["password"] = user.password
    attributs["succes_lesen"] = user.succes_lesen
    attributs["succes_horen"] = user.succes_horen
    attributs["succes_grammar"] = user.succes_grammar
