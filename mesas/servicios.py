from django.core.exceptions import ValidationError
from django.db.models import ProtectedError


def eliminar_mesa(mesa):
    try:
        mesa.delete()
    except ProtectedError:
        raise ValidationError(
            f'No se puede dar de baja la {mesa} porque tiene pedidos. '
            'Si ya no se usa, marcala como cerrada.'
        )