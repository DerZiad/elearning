"""Hören: listening model tests (audio tracks + multiple-choice questions)."""
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse

from apps.core.progress import add_success
from apps.core.session import NotLoggedIn, check_session

from .models import Choix, ModelTest, Question, ReponseHoren, Track

PER_PAGE = 5
PASS_MARK = 5  # right answers needed to validate a model test


def _test_context(test_id, message="", answers=None):
    tracks = Track.objects.filter(modeltest_id=test_id).order_by("id")
    questions = Question.objects.filter(audio__modeltest_id=test_id)
    choix = Choix.objects.filter(question__audio__modeltest_id=test_id)
    answers = answers or {}
    items = []
    for track in tracks:
        for question in questions:
            if question.audio_id != track.id:
                continue
            # wrong choices first, the right answer last (original order)
            options = [c.choix for c in choix if c.question_id == question.id] + [question.reponse]
            items.append({"track": track, "question": question, "options": options, "given": answers.get(question.quest)})
    return {
        "modeltest": get_object_or_404(ModelTest, id=test_id),
        "items": items,
        "message": message,
        "id": test_id,
        "pass_mark": PASS_MARK,
    }


def index(request):
    try:
        personne = check_session(request)
    except NotLoggedIn:
        return HttpResponseRedirect("/")

    if request.method == "POST":
        test_id = int(request.POST["id"])
        modeltest = get_object_or_404(ModelTest, id=test_id)
        questions = Question.objects.filter(audio__modeltest_id=test_id)
        note = sum(1 for q in questions if request.POST.get(q.quest) == q.reponse)
        if note >= PASS_MARK:
            ReponseHoren.objects.get_or_create(personnes=personne, modeltest=modeltest, defaults={"valid": True})
            add_success("succes_horen", 1, request)
            return HttpResponseRedirect(reverse("Horen:index"))
        context = _test_context(test_id, f"Versuch es noch einmal: {note} / {questions.count()} richtige Antworten", request.POST)
        context["note"] = note
        return render(request, "Horen/modeltest.html", context)

    test_id = request.GET.get("id")
    if test_id:
        return render(request, "Horen/modeltest.html", _test_context(int(test_id)))

    passed = ReponseHoren.objects.filter(personnes=personne).values_list("modeltest_id", flat=True)
    remaining = list(ModelTest.objects.exclude(id__in=passed).order_by("id"))
    paginator = Paginator(remaining, PER_PAGE)
    try:
        page = paginator.page(request.GET.get("page"))
    except PageNotAnInteger:
        page = paginator.page(1)
    except EmptyPage:
        page = paginator.page(paginator.num_pages)
    return render(request, "Horen/index.html", {"messages": page, "passed": len(passed)})


def poadcast(request):
    try:
        check_session(request)
    except NotLoggedIn:
        return HttpResponseRedirect("/")
    return render(request, "Horen/poadcast.html")
