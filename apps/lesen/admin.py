from django.contrib import admin

from .models import Essai, Reponse, Text, Ubung

admin.site.register(Text)
admin.site.register(Ubung)
admin.site.register(Essai)
admin.site.register(Reponse)
