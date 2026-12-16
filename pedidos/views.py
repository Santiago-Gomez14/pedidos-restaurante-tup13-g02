from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render

from mesas.models import Mesa

from . import servicios
from .forms import TomaPedidoForm
from .models import Pedido


def lista(request):
    estado_elegido = request.GET.get('estado', '')
    if estado_elegido not in Pedido.Estado.values:
        estado_elegido = ''

    pedidos = Pedido.objects.select_related('mesa', 'plato').order_by('creado')
    if estado_elegido:
        pedidos = pedidos.filter(estado=estado_elegido)
    else:
        pedidos = pedidos.exclude(estado=Pedido.Estado.ENTREGADO)

    return render(request, 'pedidos/lista.html', {
        'pedidos': pedidos,
        'estados': Pedido.Estado.choices,
        'estado_elegido': estado_elegido,
    })


def detalle(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    return render(request, 'pedidos/detalle.html', {'pedido': pedido})


def crear(request):
    mesa = None
    mesa_id = request.GET.get('mesa', '')
    if mesa_id.isdigit():
        mesa = Mesa.objects.filter(pk=mesa_id).first()

    try:
        servicios.validar_mesa(mesa)
    except ValidationError as error:
        return render(request, 'pedidos/crear.html', {
            'mesa': mesa,
            'error_mesa': error.messages[0],
        })

    if request.method == 'POST':
        form = TomaPedidoForm(request.POST)
        if form.is_valid():
            try:
                servicios.crear_pedidos(mesa, form.cantidades())
            except ValidationError as error:
                form.add_error(None, error)
            else:
                messages.success(request, f'Pedido de la {mesa} enviado a cocina.')
                return redirect('mesas:plano')
    else:
        form = TomaPedidoForm()

    return render(request, 'pedidos/crear.html', {'mesa': mesa, 'form': form})


def avanzar(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)

    if request.method == 'POST':
        try:
             servicios.avanzar_estado(pedido, desde=request.POST.get('desde', ''))
        except ValidationError as error:
            messages.error(request, error.messages[0])
        else:
            messages.success(request, f'Pedido {pedido.pk}: pasó a "{pedido.get_estado_display()}".')

    return redirect('pedidos:lista')
