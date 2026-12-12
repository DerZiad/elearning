"""Schreiben: write a text, correct a peer's text, receive your correction.

Peer-correction rule (unchanged): your own text becomes ``legal`` once you
have corrected someone else; corrections are e-mailed to their author once
that author is ``legal``.
"""
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render

from apps.core.mail import send_email
from apps.core.session import NotLoggedIn, check_session

from . import services
from .models import Correction, Excercice, Reponse

MIN_CORRECTION = 20
MIN_REMARK = 10


def _mail_correction(correction):
    send_email(
        {
            "address": correction.reponse.personne.email,
            "text": correction.text + "\n Remarques \n" + correction.remarque,
            "subject": "Correction d'exercice : " + correction.reponse.excercice.sujet,
        }
    )


def index(request):
    try:
        personne = check_session(request)
    except NotLoggedIn:
        return HttpResponseRedirect("/")

    if request.method == "GET":
        try:
            exercice = services.pick_exercise(personne)
        except IndexError:
            return render(request, "errorpagesession.html", {"error": "Tu as déjà écrit sur tous les sujets disponibles. Reviens bientôt !"})
        return render(request, "Schreiben/index.html", {"exercice": exercice})

    exercice = get_object_or_404(Excercice, id=int(request.POST["id"]))
    reponse = Reponse.objects.create(rep=request.POST["schreiben"], personne=personne, excercice=exercice)
    other = services.answer_to_correct(personne, reponse)
    if other is None:
        reponse.legal = True
        reponse.save()
        return render(
            request,
            "errorpagesession.html",
            {"error": "Ton texte est enregistré. Il n'y a pas encore d'autre texte à corriger : ta correction arrivera par email."},
        )
    return render(request, "Schreiben/reponse.html", {"reponse": other, "reponseperso": reponse})


def correction(request):
    try:
        check_session(request)
    except NotLoggedIn:
        return HttpResponseRedirect("/")
    if request.method != "POST":
        return render(request, "errorpagesession.html", {"keyword": "error", "error": "n'essaye pas de pirater"})

    textcorr = request.POST.get("correction", "")
    remarque = request.POST.get("remarque", "")
    reponse = get_object_or_404(Reponse, id=int(request.POST["idperso"]))
    etrresponse = get_object_or_404(Reponse, id=int(request.POST["id"]))
    if len(textcorr) < MIN_CORRECTION or len(remarque) < MIN_REMARK:
        context = {
            "error": f"La correction doit faire au moins {MIN_CORRECTION} caractères et la remarque {MIN_REMARK}.",
            "reponseperso": reponse,
            "reponse": etrresponse,
        }
        return render(request, "Schreiben/reponse.html", context)

    reponse.legal = True
    reponse.save()
    etrresponse.corrected = True
    etrresponse.save()

    # You corrected someone: now you may receive the correction of your text.
    own_correction = Correction.objects.filter(reponse=reponse).first()
    if reponse.corrected and own_correction:
        _mail_correction(own_correction)

    peer_correction, _ = Correction.objects.update_or_create(
        reponse=etrresponse, defaults={"text": textcorr, "remarque": remarque}
    )
    if etrresponse.legal:
        _mail_correction(peer_correction)

    context = {"keyword": "success", "success": "Ta correction a bien été reçue. Tu recevras la correction de ton texte par email."}
    return render(request, "success.html", context)
