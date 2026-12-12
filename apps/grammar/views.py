"""Grammar: course pages and the four multiple-choice exercises."""
from functools import wraps

from django.http import HttpResponseRedirect
from django.shortcuts import render

from apps.core.session import NotLoggedIn, check_session

from . import quiz as engine


def learner_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        try:
            request.personne = check_session(request)
        except NotLoggedIn:
            return HttpResponseRedirect("/")
        return view(request, *args, **kwargs)

    return wrapper


def _run_quiz(request, quiz_type):
    quiz = engine.QUIZZES[quiz_type]
    personne = request.personne

    if request.method == "POST":
        result = engine.grade(quiz, personne, request.POST, request)
        if result is None:
            return render(request, "Grammar/errorpage.html", {"error": "Veuillez sélectionner une réponse pour chaque question", "quiz": quiz})
        score, questions = result
        context = {"quiz": quiz, "questions": questions, "graded": True, "score": score, "total": len(questions)}
        return render(request, "Grammar/quiz.html", context)

    remaining = engine.remaining_questions(quiz, personne)
    if not remaining:
        return render(request, "Grammar/sucess.html", {"quiz": quiz})
    page = engine.page_of(remaining, request.GET.get("page"))
    context = {
        "quiz": quiz,
        "questions": engine.build_questions(page.object_list),
        "page_obj": page,
        "remaining": len(remaining),
    }
    return render(request, "Grammar/quiz.html", context)


@learner_required
def grammarex(request):
    return _run_quiz(request, "frage")


@learner_required
def gegenteile(request):
    return _run_quiz(request, "gegen")


@learner_required
def bartikel(request):
    return _run_quiz(request, "ba")


@learner_required
def ua(request):
    return _run_quiz(request, "ua")


@learner_required
def ubung(request):
    return render(request, "Grammar/menuubungs.html", {"quizzes": engine.QUIZZES.values()})


def _page(template):
    @learner_required
    def view(request):
        return render(request, template)

    return view


def alphabet(request):  # public on purpose (was public in the original)
    return render(request, "Grammar/cours_alphabet.html")


def pronoms(request):  # public on purpose (was public in the original)
    return render(request, "Grammar/pronoms.html")


general = _page("Grammar/general.html")
menu = _page("Grammar/menu.html")
artikel = _page("Grammar/artikelcours.html")
adjektive = _page("Grammar/adjektive.html")
pronomsindefinis = _page("Grammar/pronomsindefinis.html")
pronompersonnels = _page("Grammar/pronompersonnels.html")
adverbs = _page("Grammar/adverbs.html")
numeraux = _page("Grammar/numeraux.html")
