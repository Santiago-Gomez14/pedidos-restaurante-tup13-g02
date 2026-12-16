from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Mesa(models.Model):
    numero = models.PositiveIntegerField(
        'número',
        unique=True,
        validators=[
            MinValueValidator(1, message='El número de mesa debe ser mayor que 0.'),
        ],
        error_messages={'unique': 'Ya existe una mesa con ese número.'},
    )
    capacidad = models.PositiveIntegerField(
        'capacidad',
        validators=[
            MinValueValidator(1, message='La capacidad debe estar entre 1 y 20 personas.'),
            MaxValueValidator(20, message='La capacidad debe estar entre 1 y 20 personas.'),
        ],
    )
    abierta = models.BooleanField('abierta', default=True)

    class Meta:
        verbose_name = 'mesa'
        verbose_name_plural = 'mesas'
        ordering = ['numero']

    def __str__(self):
        return f'Mesa {self.numero}'