"""Pruebas automatizadas de modelos, servicios y vistas del módulo platos."""

from decimal import Decimal
from unittest.mock import patch
from django.core.exceptions import ValidationError
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse
from .models import Plato
from .servicios import eliminar_plato, menu_disponible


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

    def test_clean_recorta_espacios_y_rechaza_nombre_vacio_o_no_texto(self):
        plato = self.crear_plato(Decimal('5000.00'))
        plato.nombre = '  Empanada criolla  '
        plato.clean()
        self.assertEqual(plato.nombre, 'Empanada criolla')

        plato.nombre = '   '
        with self.assertRaises(ValidationError) as contexto:
            plato.clean()
        self.assertIn('nombre', contexto.exception.message_dict)

        plato.nombre = 12345
        with self.assertRaises(ValidationError) as contexto_tipo:
            plato.clean()
        self.assertIn('nombre', contexto_tipo.exception.message_dict)


class PlatoServiciosTests(TestCase):
    def test_menu_disponible_excluye_inactivos_respeta_orden_y_omite_vacias(self):
        flan = Plato.objects.create(
            nombre='Flan casero',
            categoria='postres',
            precio=Decimal('3200.00'),
            activo=True,
        )
        vacio = Plato.objects.create(
            nombre='Vacío a la parrilla',
            categoria='parrilla',
            precio=Decimal('14500.00'),
            activo=True,
        )
        asado = Plato.objects.create(
            nombre='Asado de tira',
            categoria='parrilla',
            precio=Decimal('13800.00'),
            activo=True,
        )
        vitel_tone = Plato.objects.create(
            nombre='Vitel toné',
            categoria='platos_frios',
            precio=Decimal('7900.00'),
            activo=True,
        )
        Plato.objects.create(
            nombre='Chorizo bombón (sin stock)',
            categoria='parrilla',
            precio=Decimal('4500.00'),
            activo=False,
        )
        Plato.objects.create(
            nombre='Ensalada César (inactiva)',
            categoria='ensaladas',
            precio=Decimal('6200.00'),
            activo=False,
        )

        resultado = menu_disponible()

        self.assertEqual(
            resultado,
            [
                ('Platos fríos', [vitel_tone]),
                ('Parrilla', [asado, vacio]),
                ('Postres', [flan]),
            ],
        )

    def test_eliminar_plato_sin_pedidos_lo_elimina(self):
        plato = Plato.objects.create(
            nombre='Tortilla de papas',
            categoria='platos_calientes',
            precio=Decimal('6800.00'),
            activo=True,
        )

        eliminar_plato(plato)

        self.assertFalse(Plato.objects.filter(pk=plato.pk).exists())

    def test_eliminar_plato_con_pedidos_lanza_validation_error(self):
        plato = Plato.objects.create(
            nombre='Bife de chorizo',
            categoria='parrilla',
            precio=Decimal('15200.00'),
            activo=True,
        )

        with patch.object(
            Plato,
            'delete',
            side_effect=ProtectedError('protegido', []),
        ):
            with self.assertRaises(ValidationError) as contexto:
                eliminar_plato(plato)

        self.assertEqual(
            contexto.exception.messages,
            ['No se puede borrar el plato porque tiene pedidos. Marcalo como no disponible.'],
        )


class PlatoViewsTests(TestCase):
    def setUp(self):
        self.plato = Plato.objects.create(
            nombre='Ravioles de ricota',
            categoria='pastas',
            descripcion='Con salsa fileto',
            precio=Decimal('8900.50'),
            activo=True,
        )

    def test_vista_lista_muestra_platos_y_filtra_por_categoria(self):
        otro = Plato.objects.create(
            nombre='Tiramisú',
            categoria='postres',
            precio=Decimal('4100.00'),
            activo=False,
        )

        respuesta = self.client.get(reverse('platos:lista'))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Ravioles de ricota')
        self.assertContains(respuesta, '8900,50')
        self.assertContains(respuesta, 'Tiramisú')

        respuesta_filtrada = self.client.get(
            reverse('platos:lista'),
            {'categoria': 'pastas'},
        )
        self.assertEqual(respuesta_filtrada.status_code, 200)
        self.assertContains(respuesta_filtrada, self.plato.nombre)
        self.assertNotContains(respuesta_filtrada, otro.nombre)

    def test_vista_detalle_muestra_ficha_del_plato(self):
        respuesta = self.client.get(
            reverse('platos:detalle', kwargs={'plato_id': self.plato.id})
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Ravioles de ricota')
        self.assertContains(respuesta, '8900,50')

    def test_vista_crear_valida_guarda_plato_y_redirige(self):
        datos = {
            'nombre': '  Ñoquis de papa  ',
            'categoria': 'pastas',
            'descripcion': 'Caseros',
            'precio': '7600.00',
            'activo': True,
        }
        respuesta = self.client.post(reverse('platos:crear'), data=datos)
        self.assertEqual(respuesta.status_code, 302)
        plato_creado = Plato.objects.get(nombre='Ñoquis de papa')
        self.assertEqual(plato_creado.precio, Decimal('7600.00'))

    def test_vista_crear_invalida_con_precio_cero_no_guarda(self):
        datos = {
            'nombre': 'Plato gratis',
            'categoria': 'platos_frios',
            'descripcion': '',
            'precio': '0.00',
            'activo': True,
        }
        respuesta = self.client.post(reverse('platos:crear'), data=datos)
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(Plato.objects.filter(nombre='Plato gratis').exists())

    def test_vista_editar_actualiza_plato_existente(self):
        url = reverse('platos:editar', kwargs={'plato_id': self.plato.id})
        respuesta_get = self.client.get(url)
        self.assertEqual(respuesta_get.status_code, 200)

        datos = {
            'nombre': 'Ravioles de verdura',
            'categoria': 'pastas',
            'descripcion': 'Con crema',
            'precio': '9400.00',
            'activo': False,
        }
        respuesta_post = self.client.post(url, data=datos)
        self.assertEqual(respuesta_post.status_code, 302)

        self.plato.refresh_from_db()
        self.assertEqual(self.plato.nombre, 'Ravioles de verdura')
        self.assertEqual(self.plato.precio, Decimal('9400.00'))
        self.assertFalse(self.plato.activo)

    def test_vista_eliminar_confirma_y_borra_plato(self):
        url = reverse('platos:eliminar', kwargs={'plato_id': self.plato.id})
        respuesta_get = self.client.get(url)
        self.assertEqual(respuesta_get.status_code, 200)
        self.assertContains(respuesta_get, 'Ravioles de ricota')

        respuesta_post = self.client.post(url)
        self.assertEqual(respuesta_post.status_code, 302)
        self.assertFalse(Plato.objects.filter(pk=self.plato.id).exists())