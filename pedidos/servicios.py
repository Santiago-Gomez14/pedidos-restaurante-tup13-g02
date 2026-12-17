from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction

from mesas.models import Mesa
from platos.models import Plato

from . import borrador
from .models import Pedido


def validar_mesa(mesa):
    if mesa is None:
        raise ValidationError('Elegí una mesa desde el salón para tomar el pedido.')
    if not mesa.abierta:
        raise ValidationError(f'La {mesa} está cerrada: no recibe pedidos.')
    if not mesa.ocupada:
        raise ValidationError(f'Primero ubicá a los clientes de la {mesa} en el salón.')


def crear_pedidos(mesa, cantidades):
    validar_mesa(mesa)

    if any(cantidad < 0 for cantidad in cantidades.values()):
        raise ValidationError('Las cantidades no pueden ser negativas.')

    elegidos = {plato_id: cantidad for plato_id, cantidad in cantidades.items() if cantidad > 0}
    if not elegidos:
        raise ValidationError('Elegí al menos un plato.')

    platos_por_id = {plato.pk: plato for plato in Plato.objects.filter(pk__in=elegidos)}
    no_disponibles = [plato.nombre for plato in platos_por_id.values() if not plato.activo]
    if no_disponibles:
        raise ValidationError(
            f'Ya no está disponible: {", ".join(no_disponibles)}. '
            'Sacalo del pedido y volvé a enviarlo.'
        )
    if len(platos_por_id) != len(elegidos):
        raise ValidationError('Hay platos que ya no existen en el menú.')

    pedidos = []
    with transaction.atomic():
        for plato_id, cantidad in elegidos.items():
            plato = platos_por_id[plato_id]
            pedido = Pedido(mesa=mesa, plato=plato, cantidad=cantidad, precio_unitario=plato.precio)
            pedido.full_clean()
            pedido.save()
            pedidos.append(pedido)
    return pedidos


@transaction.atomic
def confirmar_borrador(mesa, datos):
    mesa_actual = Mesa.objects.select_for_update().filter(pk=mesa.pk).first()
    validar_mesa(mesa_actual)
    borrador.comprobar_ocupacion(datos, mesa_actual)
    if Pedido.objects.filter(envio_id=datos['id']).exists():
        return False

    resumen = borrador.resumir(datos['lineas'], bloquear=True)
    if not resumen:
        raise ValidationError('Agregá al menos un plato.')
    errores = [error for linea in resumen for error in linea.errores]
    if errores:
        raise ValidationError(errores)
    revision_anterior = datos.get('revision', [])
    revision_actual = borrador.revisar(resumen)
    if [linea[0] for linea in revision_anterior] != [linea[0] for linea in revision_actual]:
        raise ValidationError('Revisá los precios del resumen antes de enviar el pedido.')
    if revision_anterior != revision_actual:
        raise ValidationError('Cambió la preparación de un plato. Revisá las indicaciones antes de enviarlo.')

    # La primera línea identifica el envío completo y evita guardarlo dos veces.
    for numero, linea in enumerate(resumen):
        pedido = Pedido(
            mesa=mesa_actual,
            plato=linea.plato,
            cantidad=linea.datos['cantidad'],
            precio_unitario=linea.precio_unitario,
            indicaciones=linea.indicaciones,
            extras=linea.extras,
            alergia_informada=linea.datos['alergia'],
            envio_id=datos['id'] if numero == 0 else None,
        )
        pedido.full_clean()
        pedido.save()
    return True


def avanzar_estado(pedido, desde=None):
    if desde is None:
        desde = pedido.estado
    if pedido.estado != desde:
        raise ValidationError(
            f'El pedido {pedido.pk} ya está en "{pedido.get_estado_display()}": no se volvió a avanzar.'
        )

    siguiente = pedido.siguiente_estado()
    actualizados = Pedido.objects.filter(pk=pedido.pk, estado=desde).update(estado=siguiente)
    if actualizados == 0:
        pedido.refresh_from_db()
        raise ValidationError(
            f'El pedido {pedido.pk} ya está en "{pedido.get_estado_display()}": no se volvió a avanzar.'
        )

    pedido.estado = siguiente
    return pedido


def pedidos_de_la_visita(mesa):
    if mesa is None or mesa.ocupada_desde is None:
        return Pedido.objects.none()
    return (
        Pedido.objects
        .filter(mesa=mesa, creado__gte=mesa.ocupada_desde)
        .select_related('plato')
        .order_by('creado')
    )


def total(pedidos):
    return sum((pedido.subtotal for pedido in pedidos if pedido.subtotal is not None), Decimal('0'))


def importes_faltantes(pedidos):
    return sum(1 for pedido in pedidos if pedido.subtotal is None)


def cuenta_de_la_mesa(mesa):
    if mesa is None or not mesa.ocupada:
        raise ValidationError('Elegí una mesa ocupada desde el salón para ver su cuenta.')
    pedidos = list(pedidos_de_la_visita(mesa))
    sin_entregar = [pedido for pedido in pedidos if pedido.estado != Pedido.Estado.ENTREGADO]
    return pedidos, total(pedidos), len(sin_entregar)
