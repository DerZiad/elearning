from django.urls import path

from . import views

app_name = "Home"
urlpatterns = [
    path("", views.principale, name="signup"),
    path("afficher", views.afficher_profil, name="afficher"),
    path("impressum", views.impressum, name="impressum"),
    path("essatials/allemagne", views.informations_german, name="germaninfo"),
    path("essatials/autriche", views.informations_autriche, name="autricheinfo"),
    path("essatials/", views.infos, name="info"),
    path("forum", views.forum, name="forum"),
    path("delete", views.delete, name="deletemessage"),
    path("edit", views.edit, name="edit"),
    path("aboutus", views.aboutus, name="aboutus"),
    path("choice", views.zhome, name="zhome"),
]
