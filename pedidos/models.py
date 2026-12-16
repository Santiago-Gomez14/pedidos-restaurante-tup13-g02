from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Pedido(models.Model):

    class Estado(models.TextChoices):
        PENDIENTE = 'pendiente', 'Pendiente'
        EN_PREPARACION = 'en_preparacion', 'En preparación'
        LISTO = 'listo', 'Listo'
        ENTREGADO = 'entregado', 'Entregado'

    mesa = models.ForeignKey(
        'mesas.Mesa',
        on_delete=models.PROTECT,
        related_name='pedidos',
    )
    plato = models.ForeignKey(
        'platos.Plato',
        on_delete=models.PROTECT,
        related_name='pedidos',
    )
    cantidad = models.PositiveIntegerField(
        'cantidad',
        validators=[MinValueValidator(1, message='La cantidad debe ser mayor que 0.')],
    )
    estado = models.CharField(
        'estado',
        max_length=20,
        choices=Estado.choices,
        default=Estado.PENDIENTE,
    )
    creado = models.DateTimeField('creado', auto_now_add=True)

    class Meta:
        verbose_name = 'pedido'
        verbose_name_plural = 'pedidos'
        ordering = ['-creado']

    def __str__(self):
        return f'{self.cantidad} x {self.plato} · {self.mesa}'

    def siguiente_estado(self):
        orden = self.Estado.values
        posicion = orden.index(self.estado)

        if posicion == len(orden) - 1:
            raise ValidationError('El pedido ya fue entregado.')

        return orden[posicion + 1]

    def etiqueta_siguiente_estado(self):
        try:
            return self.Estado(self.siguiente_estado()).label
        except ValidationError:
            return ''
