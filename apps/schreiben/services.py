"""Writing exercise logic (pick a topic, find a peer answer to correct)."""
from apps.core.randomness import pick

from .models import Excercice, Reponse


def pick_exercise(personne):
    """Random topic the learner has not written about yet (IndexError if none)."""
    done = Reponse.objects.filter(personne=personne).values_list("excercice_id", flat=True)
    return pick(list(Excercice.objects.exclude(id__in=done)))


def answer_to_correct(personne, own_answer):
    """First uncorrected answer written by somebody else, or None."""
    return (
        Reponse.objects.filter(corrected=False)
        .exclude(personne=personne)
        .exclude(id=own_answer.id)
        .order_by("id")
        .first()
    )
