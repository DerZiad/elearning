from django.urls import path

from . import views

app_name = "Lesen"
urlpatterns = [
    path("", views.generate_text, name="exo"),
]
