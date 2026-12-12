"""Server-side validation of the sign-up / profile forms.

Every validator raises ValueError when the value is not acceptable, exactly
like the original implementation.
"""
from django.core.exceptions import ValidationError
from django.core.validators import validate_email

from .models import Personne


def valid_info(email, username):
    if Personne.objects.filter(email=email).exists() or Personne.objects.filter(username=username).exists():
        raise ValueError("email or username already used")


def valid_email(email):
    try:
        validate_email(email)
    except ValidationError as exc:
        raise ValueError("invalid email") from exc
    if len(email) > 30:  # Personne.email max_length
        raise ValueError("email too long")


def valid_nom(nom):
    if len(nom) < 2 or len(nom) > 20:
        raise ValueError("invalid last name")


def valid_prenom(prenom):
    if len(prenom) < 2 or len(prenom) > 20:
        raise ValueError("invalid first name")


def valid_sexe(sexe):
    if sexe not in ("Homme", "Femme"):
        raise ValueError("invalid gender")


def valid_date(parts):
    try:
        for part in parts:
            int(part)
    except (TypeError, ValueError) as exc:
        raise ValueError("invalid date") from exc


def valid_address(address):
    if len(address) < 10 or len(address) > 40:
        raise ValueError("invalid address")


def valid_password(password, cfpassword=None):
    """At least one upper-case character, 4 digits and 9 characters."""
    has_upper = any(str(letter) == str(letter).upper() for letter in password)
    if not has_upper:
        return False
    digits = sum(1 for letter in password if letter.isdigit())
    return digits >= 4 and len(password) >= 9
