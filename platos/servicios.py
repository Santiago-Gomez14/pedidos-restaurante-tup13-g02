"""Reglas de negocio del módulo platos para CornerUp!."""

from django.core.exceptions import ValidationError
from django.db.models import Prefetch, ProtectedError
from .models import OpcionPlato, Plato


def menu_disponible():
    """
    Devuelve una lista de tuplas (nombre_categoria, [platos_activos])
    respetando el orden de Plato.CATEGORIAS, omitiendo categorías vacías
    y ordenando los platos alfabéticamente por nombre.
    """
    platos_por_categoria = {}
    variantes = Prefetch(
        'opciones', queryset=OpcionPlato.objects.filter(tipo=OpcionPlato.Tipo.VARIANTE), to_attr='variantes_carta',
    )
    for plato in Plato.objects.filter(activo=True).prefetch_related(variantes).order_by('nombre'):
        platos_por_categoria.setdefault(plato.categoria, []).append(plato)

    resultado = []
    for codigo, nombre_categoria in Plato.CATEGORIAS:
        platos_categoria = platos_por_categoria.get(codigo, [])
        if platos_categoria:
            resultado.append((nombre_categoria, platos_categoria))
    return resultado


def menu_para_mozo():
    """Como menu_disponible, pero incluye los platos pausados para mostrarlos en gris.

    Cada plato trae plato.activo: el mozo los ve, pero sin botón para agregarlos.
    """
    platos_por_categoria = {}
    variantes = Prefetch(
        'opciones', queryset=OpcionPlato.objects.filter(tipo=OpcionPlato.Tipo.VARIANTE), to_attr='variantes_carta',
    )
    for plato in Plato.objects.prefetch_related(variantes).order_by('nombre'):
        platos_por_categoria.setdefault(plato.categoria, []).append(plato)

    resultado = []
    for codigo, nombre_categoria in Plato.CATEGORIAS:
        platos_categoria = platos_por_categoria.get(codigo, [])
        if platos_categoria:
            resultado.append((nombre_categoria, platos_categoria))
    return resultado


def platos_no_disponibles():
    """Nombres de los platos pausados hoy, para avisarle al mozo."""
    return list(Plato.objects.filter(activo=False).order_by('nombre').values_list('nombre', flat=True))


def eliminar_plato(plato):
    """
    Elimina un plato del menú. Si tiene pedidos asociados protegidos por
    integridad referencial, captura ProtectedError y lanza ValidationError.
    """
    try:
        plato.delete()
    except ProtectedError as exc:
        raise ValidationError(
            'No se puede borrar el plato porque tiene pedidos. Marcalo como no disponible.'
        ) from exc
