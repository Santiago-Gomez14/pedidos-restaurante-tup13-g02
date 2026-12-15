from decimal import Decimal
from django.core.exceptions import ValidationError
from django.core.validators import MINValueValidator
from django.db import models

class Plato(models.Model):
    CATEGORIAS = [
        ('platos_frios', 'Platos fríos'),
        ('ensaladas', 'Ensaladas'),
        ('ensaladas_especiales', 'Ensaladas especiales'),
        ('platos_calientes', 'Platos calientes'),
        ('guarniciones', 'Guarniciones'),
        ('pastas', 'Pastas'),
        ('salsas', 'Salsas'),
        ('artesanales', 'Platos calientes artesanales'),
        ('parrilla', 'Parrilla'),
        ('sandwiches', 'Sándwiches'),
        ('postres', 'Postres'),
    ]

    nombre = models.CharField('Nombre', max_length=120, unique=True)
    categoria = models.CharField('Categoría', max_length=30, choices=CATEGORIAS)
    descripcion = models.TextField('Descripción / Ingredientes', blank=True)
    precio = models.DecimalField(
        'Precio ($)',
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    activo = models.BooleanField('Disponible', default=True)

    class Meta:
        verbose_name = 'plato'
        verbose_name_plural = 'platos'
        ordering = ['categoria', 'nombre']

    def __str__(self):
        return self.nombre

    def clean(self):
        super().clean()
        if self.nombre:
            self.nombre = self.nombre.strip()
        if not self.nombre:
            raise ValidationError({'nombre': 'El nombre del plato es obligatorio.'})
        if self.precio is not None and self.precio <= 0:
            raise ValidationError({'precio': 'El precio debe ser mayor a cero.'})

