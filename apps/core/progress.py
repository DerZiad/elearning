"""Success counters stored on the learner (one per skill)."""
from apps.accounts.models import Personne

COUNTERS = ("succes_lesen", "succes_horen", "succes_grammar")


def _personne(request):
    return Personne.objects.get(username=request.session["username"])


def get_success(name, request):
    if name not in COUNTERS:
        raise IndexError(name)
    return getattr(_personne(request), name)


def save_success(name, value, request):
    if name not in COUNTERS:
        raise IndexError(name)
    personne = _personne(request)
    setattr(personne, name, int(value))
    personne.save(update_fields=[name])
    request.session[name] = int(value)


def add_success(name, amount, request):
    save_success(name, get_success(name, request) + amount, request)
