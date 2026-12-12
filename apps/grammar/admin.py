from django.contrib import admin

from .models import Essai, Reponse, Ubung


class EssaiInline(admin.TabularInline):
    model = Essai
    extra = 1


@admin.register(Ubung)
class UbungAdmin(admin.ModelAdmin):
    list_display = ("frage", "losung", "type")
    list_filter = ("type",)
    inlines = [EssaiInline]


admin.site.register(Essai)
admin.site.register(Reponse)
