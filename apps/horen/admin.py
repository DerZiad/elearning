from django.contrib import admin

from .models import Choix, ModelTest, Question, ReponseHoren, Track

admin.site.register(ModelTest)
admin.site.register(Track)
admin.site.register(Question)
admin.site.register(Choix)
admin.site.register(ReponseHoren)
