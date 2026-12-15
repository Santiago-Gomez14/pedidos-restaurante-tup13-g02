from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase
from .models import Plato


class PlatoModelTests(TestCase):
    def crear_plato(self, precio):
        return Plato(
            nombre='Milanesa napolitana',
            categoria=Plato._meta.get_field('categoria').choices[0][0],
            descripcion='Con papas fritas',
            precio=precio,
            activo=True,
        )

    def test_precio_valido_pasa_validacion(self):
        plato = self.crear_plato(Decimal('8500.00'))
        plato.full_clean()

    def test_precio_cero_lanza_validation_error(self):
        plato = self.crear_plato(Decimal('0.00'))
        with self.assertRaises(ValidationError) as contexto:
            plato.full_clean()
        self.assertIn('precio', contexto.exception.message_dict)

    def test_precio_negativo_lanza_validation_error(self):
        plato = self.crear_plato(Decimal('-150.00'))
        with self.assertRaises(ValidationError) as contexto:
            plato.full_clean()
        self.assertIn('precio', contexto.exception.message_dict)

    def test_precio_no_numerico_lanza_validation_error(self):
        for valor_invalido in ['abc', Decimal('NaN')]:
            with self.subTest(precio=valor_invalido):
                plato = self.crear_plato(valor_invalido)
                with self.assertRaises(ValidationError) as contexto:
                    plato.full_clean()
                self.assertIn('precio', contexto.exception.message_dict)