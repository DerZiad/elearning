"""The multiple-choice quiz engine shared by the four grammar exercises.

The algorithm is the original one, written once instead of four times:

* GET: list the questions of one type the learner has not answered yet, six
  per page; each question shows its wrong choices (``Essai``) with the right
  answer (``losung``) inserted at a random position among the first three.
* POST: every question of the page must be answered; each right answer adds
  one point to ``succes_grammar``. Answered questions are recorded in
  ``Reponse`` so they are not asked again (for *Fragewörter* only the right
  answers are recorded, so wrong ones come back).
"""
from dataclasses import dataclass

from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator

from apps.core.progress import add_success
from apps.core.randomness import random_position

from .models import Essai, Reponse, Ubung

PER_PAGE = 6


@dataclass(frozen=True)
class Quiz:
    type: str
    title: str
    subtitle: str
    url_name: str
    record_only_correct: bool = False


QUIZZES = {
    "frage": Quiz("frage", "Fragewörter", "Fragepronomen und -adverbien unterscheiden", "Grammar:frage", True),
    "gegen": Quiz("gegen", "Adjektive und ihre Gegenteile", "Welches Adjektiv hat die gegenteilige Bedeutung?", "Grammar:gegenteile"),
    "ba": Quiz("ba", "Bestimmte Artikel", "Lerne die Artikel häufig genutzter Nomen", "Grammar:bestimmte artikel"),
    "ua": Quiz("ua", "Unbestimmte Artikel", "Welche sind die richtigen unbestimmten Artikel?", "Grammar:unbes-art"),
}


def remaining_questions(quiz, personne):
    answered = Reponse.objects.filter(pers=personne, ubung__type=quiz.type).values_list("ubung_id", flat=True)
    return list(Ubung.objects.filter(type=quiz.type).exclude(id__in=answered).order_by("id"))


def page_of(questions, page_number):
    paginator = Paginator(questions, PER_PAGE)
    try:
        return paginator.page(page_number)
    except PageNotAnInteger:
        return paginator.page(1)
    except EmptyPage:
        return paginator.page(paginator.num_pages)


def choices_for(ubung):
    """Wrong choices with the right answer inserted at a random position."""
    choices = [essai.choix for essai in Essai.objects.filter(numf=ubung)]
    choices.insert(random_position(), ubung.losung)
    return choices


def build_questions(ubungs):
    return [{"text": ubung.frage, "choices": [{"value": c, "state": ""} for c in choices_for(ubung)]} for ubung in ubungs]


def grade(quiz, personne, answers, request):
    """Score the submitted answers. Returns (score, questions) or None if incomplete."""
    ubungs = [u for u in Ubung.objects.filter(type=quiz.type) if u.frage in answers]
    expected = answers.get("_count")
    expected = int(expected) if expected and expected.isdigit() else PER_PAGE
    if not ubungs or len(ubungs) != expected:
        return None

    score = 0
    questions = []
    for ubung in ubungs:
        given = str(answers[ubung.frage])
        correct = given == str(ubung.losung)
        if correct:
            score += 1
        if correct or not quiz.record_only_correct:
            Reponse.objects.get_or_create(ubung=ubung, pers=personne, defaults={"valide": True})
        options = [ubung.losung] + [e.choix for e in Essai.objects.filter(numf=ubung)]
        questions.append(
            {
                "text": ubung.frage,
                "correct": correct,
                "choices": [
                    {"value": o, "state": "right" if o == ubung.losung else ("wrong" if o == given else "")}
                    for o in options
                ],
            }
        )
    add_success("succes_grammar", score, request)
    return score, questions
