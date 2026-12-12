from django.contrib import admin

from .models import Personne


@admin.register(Personne)
class PersonneAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "nom", "prenom", "valid", "succes_grammar", "succes_lesen", "succes_horen")
    search_fields = ("username", "email", "nom", "prenom")
    list_filter = ("valid", "Sexe")
