from django.core.exceptions import ValidationError
from django.db import transaction

from platos.models import Plato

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
            pedido = Pedido(mesa=mesa, plato=platos_por_id[plato_id], cantidad=cantidad)
            pedido.full_clean()
            pedido.save()
            pedidos.append(pedido)
    return pedidos


def avanzar_estado(pedido):
    pedido.estado = pedido.siguiente_estado()
    pedido.save(update_fields=['estado'])
    return pedido
