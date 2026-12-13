from django.core.exceptions import ValidationError
from django.db import models


class Mesa(models.Model):
    numero = models.PositiveIntegerField(
        'número',
        unique=True,
        error_messages={'unique': 'Ya existe una mesa con ese número.'},
    )
    capacidad = models.PositiveIntegerField('capacidad')
    abierta = models.BooleanField('abierta', default=True)

    class Meta:
        verbose_name = 'mesa'
        verbose_name_plural = 'mesas'
        ordering = ['numero']

    def __str__(self):
        return f'Mesa {self.numero}'

    def clean(self):
        if self.numero is not None and self.numero < 1:
            raise ValidationError({'numero': 'El número de mesa debe ser mayor que 0.'})
        if self.capacidad is not None and not 1 <= self.capacidad <= 20:
            raise ValidationError({'capacidad': 'La capacidad debe estar entre 1 y 20 personas.'})