from apps.accounts.models import Personne


def learner(request):
    """Expose the logged-in learner (or None) to every template."""
    username = getattr(request, "session", {}).get("username") if hasattr(request, "session") else None
    if not username:
        return {"learner": None}
    return {"learner": Personne.objects.filter(username=username).first()}
