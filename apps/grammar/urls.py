from django.urls import path

from . import views

app_name = "Grammar"
urlpatterns = [
    path("frage", views.grammarex, name="frage"),
    path("ubung", views.ubung, name="grammar"),
    path("gegenteile", views.gegenteile, name="gegenteile"),
    path("bestimmte-artikel", views.bartikel, name="bestimmte artikel"),
    path("alphabet", views.alphabet, name="alphabet"),
    path("menuCours", views.menu, name="menuCours"),
    path("artikel", views.artikel, name="artikel"),
    path("pronomscours", views.pronoms, name="pronoms"),
    path("adjektive", views.adjektive, name="adjektive"),
    path("pronomsindefinis", views.pronomsindefinis, name="pronomsindefinis"),
    path("pronompersonnels", views.pronompersonnels, name="pronompersonnels"),
    path("adverbes", views.adverbs, name="adverbes"),
    path("numeraux", views.numeraux, name="numeraux"),
    path("unbestimmte-artikel", views.ua, name="unbes-art"),
    path("", views.general, name="menu"),
]
