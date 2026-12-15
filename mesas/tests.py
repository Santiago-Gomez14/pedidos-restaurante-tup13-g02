from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from mesas.models import Mesa
from mesas.servicios import eliminar_mesa


class MesaModeloTest(TestCase):

    def test_mesa_valida_se_guarda(self):
        mesa = Mesa(numero=4, capacidad=4)
        mesa.full_clean()
        mesa.save()
        self.assertEqual(Mesa.objects.count(), 1)

    def test_texto_de_la_mesa(self):
        mesa = Mesa.objects.create(numero=4, capacidad=4)
        self.assertEqual(str(mesa), 'Mesa 4')

    def test_mesa_nueva_esta_abierta(self):
        mesa = Mesa.objects.create(numero=4, capacidad=4)
        self.assertTrue(mesa.abierta)

    def test_numero_cero_es_invalido(self):
        mesa = Mesa(numero=0, capacidad=4)
        with self.assertRaises(ValidationError):
            mesa.full_clean()

    def test_capacidad_cero_es_invalida(self):
        mesa = Mesa(numero=5, capacidad=0)
        with self.assertRaises(ValidationError):
            mesa.full_clean()

    def test_capacidad_mayor_a_20_es_invalida(self):
        mesa = Mesa(numero=5, capacidad=21)
        with self.assertRaises(ValidationError):
            mesa.full_clean()

    def test_numero_repetido_es_invalido(self):
        Mesa.objects.create(numero=4, capacidad=4)
        mesa = Mesa(numero=4, capacidad=2)
        with self.assertRaises(ValidationError):
            mesa.full_clean()

    def test_numero_con_texto_es_invalido(self):
        mesa = Mesa(numero='abc', capacidad=4)
        with self.assertRaises(ValidationError) as contexto:
            mesa.full_clean()
        self.assertIn('numero', contexto.exception.message_dict)

    def test_capacidad_con_texto_es_invalida(self):
        mesa = Mesa(numero=4, capacidad='abc')
        with self.assertRaises(ValidationError) as contexto:
            mesa.full_clean()
        self.assertIn('capacidad', contexto.exception.message_dict)


class MesaServiciosTest(TestCase):

    def test_eliminar_mesa_sin_pedidos(self):
        mesa = Mesa.objects.create(numero=4, capacidad=4)
        eliminar_mesa(mesa)
        self.assertEqual(Mesa.objects.count(), 0)


class MesaVistasTest(TestCase):

    def test_listado_muestra_las_mesas(self):
        Mesa.objects.create(numero=4, capacidad=4)
        respuesta = self.client.get(reverse('mesas:lista'))
        self.assertContains(respuesta, 'Mesa 4')

    def test_alta_valida_crea_la_mesa(self):
        respuesta = self.client.post(reverse('mesas:crear'), {
            'numero': 8,
            'capacidad': 6,
            'abierta': 'on',
        })
        mesa = Mesa.objects.get(numero=8)
        self.assertRedirects(respuesta, reverse('mesas:detalle', args=[mesa.pk]))

    def test_alta_invalida_no_crea_la_mesa(self):
        respuesta = self.client.post(reverse('mesas:crear'), {
            'numero': 9,
            'capacidad': 0,
        })
        self.assertEqual(Mesa.objects.count(), 0)
        self.assertContains(respuesta, 'La capacidad debe estar entre 1 y 20 personas.')

    def test_editar_permite_cerrar_la_mesa(self):
        mesa = Mesa.objects.create(numero=4, capacidad=4)
        self.client.post(reverse('mesas:editar', args=[mesa.pk]), {
            'numero': 4,
            'capacidad': 4,
        })
        mesa.refresh_from_db()
        self.assertFalse(mesa.abierta)

    def test_baja_elimina_la_mesa(self):
        mesa = Mesa.objects.create(numero=4, capacidad=4)
        respuesta = self.client.post(reverse('mesas:eliminar', args=[mesa.pk]))
        self.assertRedirects(respuesta, reverse('mesas:lista'))
        self.assertFalse(Mesa.objects.filter(pk=mesa.pk).exists())

    def test_detalle_muestra_los_datos_de_la_mesa(self):
        mesa = Mesa.objects.create(numero=4, capacidad=6)
        respuesta = self.client.get(reverse('mesas:detalle', args=[mesa.pk]))
        self.assertContains(respuesta, 'Mesa 4')
        self.assertContains(respuesta, '6 personas')

    def test_detalle_de_mesa_inexistente_da_404(self):
        respuesta = self.client.get(reverse('mesas:detalle', args=[999]))
        self.assertEqual(respuesta.status_code, 404)