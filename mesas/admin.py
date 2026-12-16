from django.contrib import admin

from mesas.models import ElementoPlano, Mesa


class MesaAdmin(admin.ModelAdmin):
    list_display = ['numero', 'capacidad', 'forma', 'abierta', 'personas', 'ocupada_desde']
    list_filter = ['abierta', 'forma']
    search_fields = ['numero']


class ElementoPlanoAdmin(admin.ModelAdmin):
    list_display = ['tipo', 'pos_x', 'pos_y', 'ancho', 'alto']
    list_filter = ['tipo']


admin.site.register(Mesa, MesaAdmin)
admin.site.register(ElementoPlano, ElementoPlanoAdmin)
