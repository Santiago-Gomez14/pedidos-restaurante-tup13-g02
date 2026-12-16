from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from mesas.models import PLANO_ANCHO, ElementoPlano, Mesa
from mesas.servicios import (
    agregar_elemento,
    cambiar_forma,
    eliminar_mesa,
    girar_elemento,
    liberar_mesa,
    mover,
    redimensionar_elemento,
    ubicar_clientes,
)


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
            'forma': 'cuadrada',
            'abierta': 'on',
        })
        mesa = Mesa.objects.get(numero=8)
        self.assertRedirects(respuesta, reverse('mesas:detalle', args=[mesa.pk]))

    def test_alta_invalida_no_crea_la_mesa(self):
        respuesta = self.client.post(reverse('mesas:crear'), {
            'numero': 9,
            'capacidad': 0,
            'forma': 'cuadrada',
        })
        self.assertEqual(Mesa.objects.count(), 0)
        self.assertContains(respuesta, 'La capacidad debe estar entre 1 y 20 personas.')

    def test_editar_permite_cerrar_la_mesa(self):
        mesa = Mesa.objects.create(numero=4, capacidad=4)
        self.client.post(reverse('mesas:editar', args=[mesa.pk]), {
            'numero': 4,
            'capacidad': 4,
            'forma': 'cuadrada',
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


class MesaPlanoModeloTest(TestCase):

    def test_mesa_nueva_esta_libre(self):
        mesa = Mesa.objects.create(numero=1, capacidad=4)
        self.assertFalse(mesa.ocupada)

    def test_mesa_que_se_sale_del_plano_es_invalida(self):
        mesa = Mesa(numero=1, capacidad=4, forma='larga', pos_x=PLANO_ANCHO - 10, pos_y=0)
        with self.assertRaises(ValidationError) as contexto:
            mesa.full_clean()
        self.assertIn('pos_x', contexto.exception.message_dict)

    def test_no_se_cierra_una_mesa_con_clientes(self):
        mesa = Mesa(numero=1, capacidad=4, personas=2, abierta=False)
        with self.assertRaises(ValidationError) as contexto:
            mesa.full_clean()
        self.assertIn('abierta', contexto.exception.message_dict)

    def test_mas_de_dos_sillas_extra_es_invalido(self):
        mesa = Mesa(numero=1, capacidad=4, sillas_extra=3)
        with self.assertRaises(ValidationError) as contexto:
            mesa.full_clean()
        self.assertIn('sillas_extra', contexto.exception.message_dict)

    def test_elemento_que_se_sale_del_plano_es_invalido(self):
        elemento = ElementoPlano(tipo='barra', pos_x=0, pos_y=500, ancho=96, alto=260)
        with self.assertRaises(ValidationError) as contexto:
            elemento.full_clean()
        self.assertIn('pos_y', contexto.exception.message_dict)


class UbicarClientesTest(TestCase):

    def setUp(self):
        self.mesa = Mesa.objects.create(numero=4, capacidad=4)

    def test_ubicar_en_mesa_libre(self):
        ubicar_clientes(self.mesa, 3)
        self.mesa.refresh_from_db()
        self.assertEqual(self.mesa.personas, 3)
        self.assertTrue(self.mesa.ocupada)

    def test_ubicar_con_sillas_extra(self):
        ubicar_clientes(self.mesa, 6, sillas_extra=2)
        self.mesa.refresh_from_db()
        self.assertEqual(self.mesa.sillas_extra, 2)

    def test_no_entran_mas_personas_que_sillas(self):
        with self.assertRaises(ValidationError):
            ubicar_clientes(self.mesa, 7, sillas_extra=2)
        self.mesa.refresh_from_db()
        self.assertFalse(self.mesa.ocupada)

    def test_no_se_ubica_en_mesa_cerrada(self):
        self.mesa.abierta = False
        self.mesa.save()
        with self.assertRaises(ValidationError):
            ubicar_clientes(self.mesa, 2)

    def test_no_se_ubica_en_mesa_ocupada(self):
        ubicar_clientes(self.mesa, 2)
        with self.assertRaises(ValidationError):
            ubicar_clientes(self.mesa, 2)

    def test_no_se_agregan_mas_de_dos_sillas(self):
        with self.assertRaises(ValidationError):
            ubicar_clientes(self.mesa, 2, sillas_extra=3)

    def test_liberar_mesa(self):
        ubicar_clientes(self.mesa, 5, sillas_extra=1)
        liberar_mesa(self.mesa)
        self.mesa.refresh_from_db()
        self.assertEqual(self.mesa.personas, 0)
        self.assertEqual(self.mesa.sillas_extra, 0)

    def test_no_se_da_de_baja_una_mesa_con_clientes(self):
        ubicar_clientes(self.mesa, 2)
        with self.assertRaises(ValidationError):
            eliminar_mesa(self.mesa)
        self.assertTrue(Mesa.objects.filter(pk=self.mesa.pk).exists())


class ArmarPlanoTest(TestCase):

    def test_mover_mesa(self):
        mesa = Mesa.objects.create(numero=1, capacidad=4, pos_x=100, pos_y=100)
        mover(mesa, 'derecha')
        mesa.refresh_from_db()
        self.assertEqual(mesa.pos_x, 120)

    def test_mover_no_saca_la_mesa_del_plano(self):
        mesa = Mesa.objects.create(numero=1, capacidad=4, pos_x=0, pos_y=0)
        mover(mesa, 'izquierda')
        mesa.refresh_from_db()
        self.assertEqual(mesa.pos_x, 0)

    def test_cambiar_forma_acomoda_la_mesa_dentro_del_plano(self):
        mesa = Mesa.objects.create(numero=1, capacidad=4, pos_x=PLANO_ANCHO - 84, pos_y=0)
        cambiar_forma(mesa, 'larga')
        mesa.refresh_from_db()
        self.assertEqual(mesa.forma, 'larga')
        self.assertLessEqual(mesa.pos_x + mesa.ancho, PLANO_ANCHO)

    def test_agregar_elemento(self):
        elemento = agregar_elemento('barra')
        self.assertEqual(elemento.ancho, 96)
        self.assertEqual(ElementoPlano.objects.count(), 1)

    def test_girar_elemento(self):
        elemento = agregar_elemento('entrada')
        girar_elemento(elemento)
        elemento.refresh_from_db()
        self.assertEqual((elemento.ancho, elemento.alto), (24, 120))

    def test_agrandar_elemento(self):
        elemento = agregar_elemento('cocina')
        redimensionar_elemento(elemento, 40)
        elemento.refresh_from_db()
        self.assertEqual(elemento.ancho, 200)


class PlanoVistasTest(TestCase):

    def setUp(self):
        self.mesa = Mesa.objects.create(numero=4, capacidad=4)

    def test_plano_muestra_las_mesas(self):
        respuesta = self.client.get(reverse('mesas:plano'))
        self.assertContains(respuesta, 'Mesa 4')

    def test_ubicar_desde_el_plano(self):
        respuesta = self.client.post(reverse('mesas:ubicar', args=[self.mesa.pk]), {
            'personas': 3,
            'sillas_extra': 0,
        })
        self.assertEqual(respuesta.status_code, 302)
        self.mesa.refresh_from_db()
        self.assertEqual(self.mesa.personas, 3)

    def test_ubicar_de_mas_muestra_error_y_no_ocupa(self):
        respuesta = self.client.post(reverse('mesas:ubicar', args=[self.mesa.pk]), {
            'personas': 9,
            'sillas_extra': 0,
        }, follow=True)
        self.assertContains(respuesta, 'Faltan 5 sillas')
        self.mesa.refresh_from_db()
        self.assertFalse(self.mesa.ocupada)

    def test_armar_mueve_la_mesa(self):
        x_antes = self.mesa.pos_x
        self.client.post(reverse('mesas:armar_mesa', args=[self.mesa.pk]), {'accion': 'abajo'})
        self.mesa.refresh_from_db()
        self.assertEqual(self.mesa.pos_x, x_antes)
        self.assertEqual(self.mesa.pos_y, 280)

    def test_armar_agrega_un_elemento(self):
        self.client.post(reverse('mesas:nuevo_elemento'), {'tipo': 'entrada'})
        self.assertTrue(ElementoPlano.objects.filter(tipo='entrada').exists())

    def test_pantalla_de_armado(self):
        respuesta = self.client.get(reverse('mesas:armar'))
        self.assertContains(respuesta, 'Armá tu plano')

