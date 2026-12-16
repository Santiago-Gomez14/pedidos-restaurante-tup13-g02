from django.contrib import admin

from .models import Pedido


class PedidoAdmin(admin.ModelAdmin):
    list_display = ['mesa', 'plato', 'cantidad', 'estado', 'creado']
    list_filter = ['estado']
    readonly_fields = ['creado']


admin.site.register(Pedido, PedidoAdmin)
