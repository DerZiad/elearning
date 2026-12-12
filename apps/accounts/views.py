"""Sign up (2 steps + e-mail code), sign in, password recovery."""
import datetime

from django.contrib.auth import authenticate, get_user_model, login as staff_login
from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render
from django.urls import reverse

from apps.core.mail import send_email
from apps.core.randomness import confirmation_code
from apps.core.session import NotLoggedIn, check_session, has_session, store_in_session

from . import signup_checks
from . import validators as valid
from .models import Personne, hash_password


def _send_confirmation_code(request, email):
    code = confirmation_code()
    request.session["codeG"] = code
    send_email(
        {
            "address": email,
            "text": f"Votre code de confirmation est {code}",
            "subject": "Confirmation de votre compte deutsch lernen",
        },
        request,
    )


def _redirect_if_logged_in(request):
    try:
        check_session(request)
        return HttpResponseRedirect("/")
    except NotLoggedIn:
        return None


def inscription(request):
    if (redirect := _redirect_if_logged_in(request)) is not None:
        return redirect

    if request.method == "GET":
        if has_session(request):
            return HttpResponseRedirect("/")
        return render(request, "login/signup.html")

    step = request.POST.get("id")
    if step == "1":
        return JsonResponse(signup_checks.check_first_panel(request))
    if step == "2":
        return JsonResponse(signup_checks.check_second_panel(request))

    try:
        attribut = request.POST
        nom = attribut["nom"]
        prenom = attribut["prenom"]
        birthday = attribut["datedenaissance"]
        username = attribut["username"]
        password = attribut["password"]
        email = attribut["email"]
        sexe = attribut["sexe"]
        address = attribut["address"]
        day, month, year = birthday.split("-")
        valid.valid_nom(nom)
        valid.valid_prenom(prenom)
        valid.valid_sexe(sexe)
        valid.valid_address(address)
        valid.valid_email(email)
        valid.valid_info(email, username)
        if not valid.valid_password(password, password):
            raise ValueError("weak password")
        personne = Personne.objects.create(
            nom=nom,
            prenom=prenom,
            datedenaissance=datetime.date(year=int(year), month=int(month), day=int(day)),
            username=username,
            password=hash_password(password),
            email=email,
            Sexe=sexe,
            Address=address,
        )
    except (KeyError, ValueError):
        return HttpResponse("You re trying to hack")

    _send_confirmation_code(request, email)
    return render(request, "login/notvalid.html", {"error": "", "email": personne.email})


def _staff_account(request, identifier, password):
    """The admin account (Django staff) may also sign in here, by username or email."""
    username = identifier
    if "@" in identifier:
        match = get_user_model().objects.filter(email__iexact=identifier).first()
        username = match.get_username() if match else None
    user = authenticate(request, username=username, password=password) if username else None
    return user if user is not None and user.is_staff else None


def seconnecter(request):
    if (redirect := _redirect_if_logged_in(request)) is not None:
        return redirect

    if request.method != "POST":
        if has_session(request):
            return HttpResponseRedirect("/")
        return render(request, "login/signin.html")

    email = request.POST.get("email", "")
    password = request.POST.get("password", "")
    user = Personne.objects.filter(email=email, password=hash_password(password)).first()
    if user is None:
        if (staff := _staff_account(request, email, password)) is not None:
            staff_login(request, staff)
            return HttpResponseRedirect(reverse("admin:index"))
        return render(request, "login/signin.html", {"erreur": "Email ou mot de passe non valide", "email": email})
    if user.valid:
        store_in_session(request, user)
        return HttpResponseRedirect("/")
    _send_confirmation_code(request, user.email)
    return render(request, "login/notvalid.html", {"email": user.email})


def confirm(request):
    if (redirect := _redirect_if_logged_in(request)) is not None:
        return redirect
    if request.method != "POST":
        return HttpResponseRedirect(reverse("Authentification:signin"))

    code = request.POST.get("code")
    email = request.POST.get("email")
    personne = Personne.objects.filter(email=email).first()
    if code is None or personne is None:
        return render(request, "login/notvalid.html", {"codeerror": "Vous êtes introuvable", "email": email})
    if code.strip() == str(request.session.get("codeG")):
        personne.valid = True
        personne.save()
        store_in_session(request, personne)
        return HttpResponseRedirect("/")
    return render(request, "login/notvalid.html", {"codeerror": "Votre code est erroné", "email": email})


def disconnect(request):
    request.session.flush()
    request.session.clear_expired()
    return HttpResponseRedirect("/")


def suprimer_not_valid(request):
    """Delete an account that was never confirmed (from the code page)."""
    if request.method == "POST":
        Personne.objects.filter(email=request.POST.get("email"), valid=False).delete()
    return HttpResponseRedirect("/")


def recover_password(request):
    if (redirect := _redirect_if_logged_in(request)) is not None:
        return redirect

    if request.method == "GET":
        code = request.GET.get("id")
        if code and code == request.session.get("codeh"):
            return render(request, "recover/password.html", {"id": code})
        return render(request, "recover/recoverpassword.html")

    code = confirmation_code()
    email = request.POST["email"]
    link = request.build_absolute_uri(reverse("Authentification:recover")) + "?id=" + code
    request.session["codeh"] = str(code)
    request.session["email"] = email
    send_email(
        {
            "address": email,
            "text": "Votre lien de récupération de mot de passe est : " + link,
            "subject": "Récupérer le mot de passe",
        },
        request,
    )
    return render(request, "recover/message.html")


def change_password(request):
    if (redirect := _redirect_if_logged_in(request)) is not None:
        return redirect
    if request.method != "POST":
        return HttpResponseRedirect(reverse("Authentification:recover"))

    code = request.POST.get("id")
    if not code or code != request.session.get("codeh"):
        return HttpResponseRedirect(reverse("Authentification:recover"))

    password = request.POST["password"]
    if not valid.valid_password(password, request.POST.get("cfpassword")):
        context = {
            "id": code,
            "message": "Le mot de passe doit contenir au moins 9 caractères, une lettre majuscule et 4 chiffres.",
        }
        return render(request, "recover/password.html", context)

    personne = Personne.objects.filter(email=request.session.get("email")).first()
    if personne is None:
        return render(request, "recover/recoverpassword.html", {"message": "Aucun compte avec cet email."})
    personne.password = hash_password(password)
    personne.save()
    request.session["codeh"] = None
    if personne.valid:
        store_in_session(request, personne)
        return HttpResponseRedirect("/")
    _send_confirmation_code(request, personne.email)
    return render(request, "login/notvalid.html", {"email": personne.email})
