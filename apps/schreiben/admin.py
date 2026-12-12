from django.contrib import admin

from .models import Correction, Excercice, Reponse

admin.site.register(Excercice)
admin.site.register(Reponse)
admin.site.register(Correction)
