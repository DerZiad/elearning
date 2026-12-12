"""Landing page, learner dashboard, forum, profile and static info pages."""
import datetime

from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import render

from apps.accounts import validators as valid
from apps.accounts.models import Personne, hash_password
from apps.core.mail import send_email
from apps.core.randomness import confirmation_code
from apps.core.session import NotLoggedIn, check_session
from apps.core.uploads import rename_picture
from apps.grammar import models as grammar
from apps.horen import models as horen
from apps.lesen import models as lesen
from apps.schreiben.models import Correction, Reponse

from .forum import contains_bad_word
from .models import Message

MESSAGES_PER_PAGE = 5
DEFAULT_PHOTO = "pictures/user_200_200.jpg"


def _page(queryset, request, per_page):
    paginator = Paginator(queryset, per_page)
    try:
        return paginator.page(request.GET.get("page"))
    except PageNotAnInteger:
        return paginator.page(1)
    except EmptyPage:
        return paginator.page(paginator.num_pages)


def principale(request):
    """Public landing page, or the learner dashboard once logged in."""
    try:
        personne = check_session(request)
    except NotLoggedIn:
        return render(request, "Home.html")
    nbexo = grammar.Ubung.objects.count() + lesen.Ubung.objects.count() + horen.ModelTest.objects.count()
    total = personne.total_success
    context = {
        "total": total,
        "nbexo": nbexo,
        "progress": min(100, round(100 * total / nbexo)) if nbexo else 0,
        "personne": personne,
    }
    return render(request, "session/session.html", context)


def afficher_profil(request):
    try:
        personne = check_session(request)
    except NotLoggedIn:
        return HttpResponseRedirect("/")
    return render(request, "afficher/profil.html", {"personne": personne})


def impressum(request):
    return render(request, "impressum.html")


def informations_german(request):
    return render(request, "Info/German.html")


def informations_autriche(request):
    return render(request, "Info/Autriche.html")


def infos(request):
    choice = request.POST.get("id")
    if choice == "1":
        return informations_german(request)
    if choice == "2":
        return informations_autriche(request)
    return render(request, "Info/info.html")


def forum(request):
    try:
        personne = check_session(request)
    except NotLoggedIn:
        return HttpResponseRedirect("/")

    erreur = ""
    if request.method == "POST":
        sujet = request.POST.get("subject", "").strip()
        message = request.POST.get("message", "").strip()
        if not sujet or not message:
            erreur = "Le sujet et le message sont obligatoires"
        elif contains_bad_word(sujet, message):
            erreur = "Veuillez ne pas dire de gros mots"
        else:
            Message.objects.create(message=message, personne=personne, subject=sujet)
            return HttpResponseRedirect(request.path)

    messages = Message.objects.select_related("personne").order_by("-id")
    context = {"messages": _page(messages, request, MESSAGES_PER_PAGE), "erreur": erreur}
    return render(request, "forum/forum.html", context)


def delete(request):
    """Delete one of your own forum messages."""
    try:
        personne = check_session(request)
    except NotLoggedIn:
        return HttpResponseRedirect("/")
    Message.objects.filter(id=request.GET.get("id"), personne=personne).delete()
    return HttpResponseRedirect("/forum")


def _delete_account(request, personne):
    for rep in Reponse.objects.filter(personne=personne):
        Correction.objects.filter(reponse=rep).delete()
        rep.delete()
    Message.objects.filter(personne=personne).delete()
    horen.ReponseHoren.objects.filter(personnes=personne).delete()
    grammar.Reponse.objects.filter(pers=personne).delete()
    lesen.Reponse.objects.filter(pers=personne).delete()
    personne.delete()
    request.session.flush()
    request.session.clear_expired()
    return HttpResponseRedirect("/")


def _change_email_first(request, personne):
    email = request.POST.get("email", "")
    context = {}
    if personne.password != hash_password(request.POST.get("password", "")):
        context["success"] = "Faux"
        context["errorfirst"] = "Mot de passe incorrect"
    elif Personne.objects.filter(email=email).exists():
        context["success"] = "Faux"
        context["errorfirst"] = "Email déjà existant"
    else:
        code = confirmation_code()
        request.session["code"] = code
        request.session["nemail"] = email
        send_email({"address": email, "text": "Votre code de changement est " + code, "subject": "Changer l'email"}, request)
        context["success"] = "Vrai"
    return JsonResponse(context)


def _change_email_second(request, personne):
    context = {}
    if request.session.get("code") and request.session.get("code") == request.POST.get("code"):
        personne.email = request.session["nemail"]
        personne.save()
        request.session["email"] = personne.email
        context["success"] = "Vrai"
    else:
        context["success"] = "Faux"
        context["errorfirst"] = "Le code est incorrect"
    return JsonResponse(context)


def _change_password(request, personne):
    normalpassword = request.POST.get("normalpassword", "")
    newpassword = request.POST.get("newpassword", "")
    cnewpassword = request.POST.get("cnewpassword", "")
    context = {"success": "Faux"}
    if len(newpassword) < 9:
        context["errorsecond"] = "Le mot de passe doit contenir au moins 9 caractères"
    elif newpassword != cnewpassword:
        context["errorsecond"] = "Le nouveau mot de passe doit être identique à la confirmation"
    elif hash_password(normalpassword) != personne.password:
        context["errorsecond"] = "Votre mot de passe est incorrect"
    else:
        personne.password = hash_password(newpassword)
        personne.save()
        context = {"success": "Vrai"}
    return JsonResponse(context)


def _change_info(request, personne):
    try:
        nom = request.POST["nom"]
        prenom = request.POST["prenom"]
        address = request.POST["address"]
        dateday = request.POST["dateday"]
        datemonth = request.POST["datemonth"]
        dateyear = request.POST["dateyear"]
        sexe = request.POST["sexe"]
        valid.valid_nom(nom)
        valid.valid_prenom(prenom)
        valid.valid_date([dateday, datemonth, dateyear])
        valid.valid_sexe(sexe)
        personne.datedenaissance = datetime.date(year=int(dateyear), month=int(datemonth), day=int(dateday))
    except (KeyError, ValueError):
        return _editor(request, personne, errorthid="Vous avez une erreur dans vos informations")
    personne.nom = nom
    personne.prenom = prenom
    personne.Address = address
    personne.Sexe = sexe
    personne.save()
    return _editor(request, personne, saved="Vos informations ont été enregistrées")


def _change_picture(request, personne):
    fonction = request.POST.get("fonction")
    if fonction == "add":
        try:
            personne.photo = rename_picture(request.FILES["photo"])
            personne.save()
        except (KeyError, ValueError):
            return _editor(request, personne, errorimage="Le fichier doit être une image jpg, jpeg ou png")
    elif fonction == "remove":
        personne.photo = DEFAULT_PHOTO
        personne.save()
    return _editor(request, personne)


def _editor(request, personne, **extra):
    context = {
        "personne": personne,
        "years": range(datetime.date.today().year - 5, 1920, -1),
        "months": [
            (1, "Janvier"), (2, "Février"), (3, "Mars"), (4, "Avril"), (5, "Mai"), (6, "Juin"),
            (7, "Juillet"), (8, "Août"), (9, "Septembre"), (10, "Octobre"), (11, "Novembre"), (12, "Décembre"),
        ],
        "days": range(1, 32),
        **extra,
    }
    return render(request, "editor/editor.html", context)


EDIT_ACTIONS = {
    "delete": _delete_account,
    "changeemailfirst": _change_email_first,
    "changemailsecond": _change_email_second,
    "changepassword": _change_password,
    "changeinfo": _change_info,
    "changepic": _change_picture,
}


def edit(request):
    """Profile preferences: e-mail, password, personal info, photo, delete."""
    try:
        personne = check_session(request)
    except NotLoggedIn:
        return HttpResponseRedirect("/")
    if request.method == "POST":
        action = EDIT_ACTIONS.get(request.POST.get("action"))
        if action:
            return action(request, personne)
    return _editor(request, personne)


def aboutus(request):
    try:
        check_session(request)
        return render(request, "aboutus/aboutussession.html")
    except NotLoggedIn:
        return render(request, "aboutus/aboutusnotsession.html")


def zhome(request):
    try:
        check_session(request)
    except NotLoggedIn:
        return HttpResponseRedirect("/")
    return render(request, "zhome.html")
