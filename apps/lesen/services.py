"""Reading exercise logic."""
from apps.core.randomness import pick, random_position

from .models import Essai, Reponse, Text, Ubung


def unanswered_questions(personne):
    answered = Reponse.objects.filter(pers=personne).values_list("ubung_id", flat=True)
    return list(Ubung.objects.filter(type="frage").exclude(id__in=answered))


def random_text(ubungs):
    """Pick a random text among the ones that still have unanswered questions."""
    text_ids = sorted({ubung.numtext_id for ubung in ubungs})
    return Text.objects.get(id=pick(text_ids))


def questions_for(text):
    questions = []
    for ubung in Ubung.objects.filter(numtext=text):
        choices = [essai.choix for essai in Essai.objects.filter(numf=ubung)]
        choices.insert(random_position(), ubung.losung)
        questions.append({"text": ubung.frage, "choices": [{"value": c, "state": ""} for c in choices]})
    return questions
