from django.contrib import admin

from mesas.models import Mesa


class MesaAdmin(admin.ModelAdmin):
    list_display = ['numero', 'capacidad', 'abierta']
    list_filter = ['abierta']
    search_fields = ['numero']


admin.site.register(Mesa, MesaAdmin)
