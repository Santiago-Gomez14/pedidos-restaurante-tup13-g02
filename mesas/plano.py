"""Cálculos para dibujar el plano del salón (sin JavaScript)."""
import math

TAMANO_SILLA = 14
SEPARACION_SILLA = 14


def sillas_de(mesa):
    """Posición de cada silla alrededor de la mesa, relativa a la mesa."""
    total = mesa.capacidad + mesa.sillas_extra
    radio_x = mesa.ancho / 2 + SEPARACION_SILLA
    radio_y = mesa.alto / 2 + SEPARACION_SILLA
    sillas = []
    for i in range(total):
        angulo = 2 * math.pi * i / total - math.pi / 2
        sillas.append({
            'x': round(mesa.ancho / 2 + radio_x * math.cos(angulo) - TAMANO_SILLA / 2),
            'y': round(mesa.alto / 2 + radio_y * math.sin(angulo) - TAMANO_SILLA / 2),
            'extra': i >= mesa.capacidad,
        })
    return sillas


def estado_de(mesa):
    if not mesa.abierta:
        return 'cerrada'
    if mesa.ocupada:
        return 'ocupada'
    return 'libre'


def mesas_del_plano(mesas, seleccionada=None):
    resultado = []
    for mesa in mesas:
        resultado.append({
            'mesa': mesa,
            'estado': estado_de(mesa),
            'elegida': seleccionada is not None and mesa.pk == seleccionada.pk,
            'sillas': sillas_de(mesa),
        })
    return resultado
