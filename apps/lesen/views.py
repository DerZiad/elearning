"""Lesen: read a text and answer its comprehension questions."""
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render

from apps.core.progress import add_success
from apps.core.session import NotLoggedIn, check_session

from . import services
from .models import Essai, Reponse, Text, Ubung


def generate_text(request):
    try:
        personne = check_session(request)
    except NotLoggedIn:
        return HttpResponseRedirect("/")

    if request.method == "POST":
        text = get_object_or_404(Text, id=int(request.POST["id"]))
        ubungs = list(Ubung.objects.filter(type="frage", numtext=text))
        answers = request.POST
        if any(ubung.frage not in answers for ubung in ubungs):
            return render(request, "errorpagesession.html", {"error": "Veuillez répondre à toutes les questions"})

        score = 0
        questions = []
        for ubung in ubungs:
            given = str(answers[ubung.frage])
            correct = given == str(ubung.losung)
            score += int(correct)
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
        add_success("succes_lesen", score, request)
        context = {"textf": text, "questions": questions, "graded": True, "score": score, "total": len(questions)}
        return render(request, "Lesen/ubungs.html", context)

    remaining = services.unanswered_questions(personne)
    if not remaining:
        return render(request, "success.html", {"success": "Bravo ! Tu as lu tous les textes disponibles."})
    text = services.random_text(remaining)
    return render(request, "Lesen/ubungs.html", {"textf": text, "questions": services.questions_for(text)})
