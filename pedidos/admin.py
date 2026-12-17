from django.contrib import admin

from .models import Pedido


class PedidoAdmin(admin.ModelAdmin):
    list_display = ['mesa', 'plato', 'cantidad', 'estado', 'creado']
    list_filter = ['estado']
    readonly_fields = ['creado', 'precio_unitario', 'indicaciones', 'extras', 'alergia_informada']

    def save_model(self, request, obj, form, change):
        if not change:
            obj.precio_unitario = obj.plato.precio
        super().save_model(request, obj, form, change)


admin.site.register(Pedido, PedidoAdmin)
