from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from mesas.models import Mesa
from mesas.servicios import eliminar_mesa
from platos.models import Plato

from .models import Pedido
from .servicios import avanzar_estado, crear_pedidos


class DatosDePrueba(TestCase):

    def setUp(self):
        self.mesa = Mesa.objects.create(numero=1, capacidad=4, personas=2)
        self.mesa_sin_clientes = Mesa.objects.create(numero=2, capacidad=4)
        self.mesa_cerrada = Mesa.objects.create(numero=3, capacidad=4, abierta=False)
        self.ravioles = Plato.objects.create(
            nombre='Ravioles', categoria='pastas', precio=Decimal('5000.00')
        )
        self.flan = Plato.objects.create(
            nombre='Flan', categoria='postres', precio=Decimal('2500.00')
        )
        self.no_disponible = Plato.objects.create(
            nombre='Locro', categoria='platos_calientes', precio=Decimal('6000.00'), activo=False
        )


class PedidoModeloTest(DatosDePrueba):

    def test_cantidad_valida(self):
        pedido = Pedido(mesa=self.mesa, plato=self.ravioles, cantidad=2)
        pedido.full_clean()

    def test_cantidad_cero_es_invalida(self):
        pedido = Pedido(mesa=self.mesa, plato=self.ravioles, cantidad=0)
        with self.assertRaises(ValidationError):
            pedido.full_clean()


class CrearPedidosTest(DatosDePrueba):

    def test_crea_un_pedido_por_plato(self):
        pedidos = crear_pedidos(self.mesa, {self.ravioles.pk: 2, self.flan.pk: 1})
        self.assertEqual(len(pedidos), 2)
        self.assertEqual(Pedido.objects.count(), 2)
        self.assertTrue(all(p.estado == Pedido.Estado.PENDIENTE for p in pedidos))

    def test_ignora_platos_con_cantidad_cero(self):
        crear_pedidos(self.mesa, {self.ravioles.pk: 2, self.flan.pk: 0})
        self.assertEqual(Pedido.objects.count(), 1)

    def test_mesa_cerrada_no_recibe_pedidos(self):
        with self.assertRaises(ValidationError):
            crear_pedidos(self.mesa_cerrada, {self.ravioles.pk: 1})
        self.assertEqual(Pedido.objects.count(), 0)

    def test_mesa_sin_clientes_no_recibe_pedidos(self):
        with self.assertRaises(ValidationError):
            crear_pedidos(self.mesa_sin_clientes, {self.ravioles.pk: 1})
        self.assertEqual(Pedido.objects.count(), 0)

    def test_plato_no_disponible(self):
        with self.assertRaises(ValidationError):
            crear_pedidos(self.mesa, {self.ravioles.pk: 1, self.no_disponible.pk: 1})
        self.assertEqual(Pedido.objects.count(), 0)

    def test_sin_ningun_plato(self):
        with self.assertRaises(ValidationError):
            crear_pedidos(self.mesa, {self.ravioles.pk: 0, self.flan.pk: 0})
        self.assertEqual(Pedido.objects.count(), 0)

    def test_cantidad_negativa(self):
        with self.assertRaises(ValidationError):
            crear_pedidos(self.mesa, {self.ravioles.pk: -1})
        self.assertEqual(Pedido.objects.count(), 0)


class AvanzarEstadoTest(DatosDePrueba):

    def setUp(self):
        super().setUp()
        self.pedido = crear_pedidos(self.mesa, {self.ravioles.pk: 1})[0]

    def test_avanza_en_orden(self):
        avanzar_estado(self.pedido)
        self.assertEqual(self.pedido.estado, Pedido.Estado.EN_PREPARACION)
        avanzar_estado(self.pedido)
        self.assertEqual(self.pedido.estado, Pedido.Estado.LISTO)
        avanzar_estado(self.pedido)
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado, Pedido.Estado.ENTREGADO)

    def test_pedido_entregado_no_avanza(self):
        for _ in range(3):
            avanzar_estado(self.pedido)
        with self.assertRaises(ValidationError):
            avanzar_estado(self.pedido)


class PedidoVistaTest(DatosDePrueba):

    def test_crear_muestra_el_menu(self):
        respuesta = self.client.get(reverse('pedidos:crear') + f'?mesa={self.mesa.pk}')
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Pedido · Mesa 1')
        self.assertContains(respuesta, 'Ravioles')
        self.assertNotContains(respuesta, 'Locro')

    def test_crear_con_mesa_sin_clientes_avisa(self):
        respuesta = self.client.get(reverse('pedidos:crear') + f'?mesa={self.mesa_sin_clientes.pk}')
        self.assertContains(respuesta, 'Primero ubicá a los clientes')

    def test_post_crea_pedidos_y_vuelve_al_salon(self):
        respuesta = self.client.post(
            reverse('pedidos:crear') + f'?mesa={self.mesa.pk}',
            {f'plato_{self.ravioles.pk}': 2, f'plato_{self.flan.pk}': 1},
        )
        self.assertRedirects(respuesta, reverse('mesas:plano'))
        self.assertEqual(Pedido.objects.count(), 2)

    def test_lista_no_muestra_entregados(self):
        pedido = crear_pedidos(self.mesa, {self.ravioles.pk: 1})[0]
        for _ in range(3):
            avanzar_estado(pedido)
        respuesta = self.client.get(reverse('pedidos:lista'))
        self.assertNotContains(respuesta, 'Ravioles')

    def test_filtro_entregados_muestra_el_historial(self):
        pedido = crear_pedidos(self.mesa, {self.ravioles.pk: 1})[0]
        for _ in range(3):
            avanzar_estado(pedido)
        respuesta = self.client.get(reverse('pedidos:lista') + '?estado=entregado')
        self.assertContains(respuesta, 'Ravioles')

    def test_avanzar_por_post_cambia_el_estado(self):
        pedido = crear_pedidos(self.mesa, {self.ravioles.pk: 1})[0]
        respuesta = self.client.post(reverse('pedidos:avanzar', args=[pedido.pk]), {'desde': 'pendiente'})
        self.assertRedirects(respuesta, reverse('pedidos:lista'))
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, Pedido.Estado.EN_PREPARACION)


class EliminarMesaConPedidosTest(DatosDePrueba):

    def test_no_se_puede_eliminar_una_mesa_con_pedidos(self):
        crear_pedidos(self.mesa, {self.ravioles.pk: 1})
        self.mesa.personas = 0
        self.mesa.save()
        with self.assertRaises(ValidationError):
            eliminar_mesa(self.mesa)
        self.assertTrue(Mesa.objects.filter(pk=self.mesa.pk).exists())


class PlatoDesactivadoTest(DatosDePrueba):

    def test_servicio_nombra_el_plato_no_disponible(self):
        with self.assertRaisesMessage(ValidationError, 'Ya no está disponible: Locro'):
            crear_pedidos(self.mesa, {self.ravioles.pk: 1, self.no_disponible.pk: 1})
        self.assertEqual(Pedido.objects.count(), 0)

    def test_plato_desactivado_despues_de_abrir_el_formulario(self):
        self.flan.activo = False
        self.flan.save()
        respuesta = self.client.post(
            reverse('pedidos:crear') + f'?mesa={self.mesa.pk}',
            {f'plato_{self.ravioles.pk}': 1, f'plato_{self.flan.pk}': 2},
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'Ya no está disponible: Flan')
        self.assertEqual(Pedido.objects.count(), 0)


class DobleEnvioTest(DatosDePrueba):

    def setUp(self):
        super().setUp()
        self.pedido = crear_pedidos(self.mesa, {self.ravioles.pk: 1})[0]

    def test_servicio_rechaza_un_estado_de_partida_viejo(self):
        avanzar_estado(self.pedido, desde=Pedido.Estado.PENDIENTE)
        with self.assertRaises(ValidationError):
            avanzar_estado(self.pedido, desde=Pedido.Estado.PENDIENTE)
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado, Pedido.Estado.EN_PREPARACION)

    def test_doble_envio_de_avanzar_no_saltea_estados(self):
        url = reverse('pedidos:avanzar', args=[self.pedido.pk])
        self.client.post(url, {'desde': 'pendiente'})
        respuesta = self.client.post(url, {'desde': 'pendiente'}, follow=True)
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado, Pedido.Estado.EN_PREPARACION)
        self.assertContains(respuesta, 'ya está en')
