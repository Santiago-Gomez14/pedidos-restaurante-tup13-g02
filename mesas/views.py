from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render

from mesas.forms import MesaForm
from mesas.models import Mesa
from mesas.servicios import eliminar_mesa


def lista(request):
    mesas = Mesa.objects.all()
    return render(request, 'mesas/lista.html', {'mesas': mesas})


def detalle(request, pk):
    mesa = get_object_or_404(Mesa, pk=pk)
    return render(request, 'mesas/detalle.html', {'mesa': mesa})


def crear(request):
    if request.method == 'POST':
        form = MesaForm(request.POST)
        if form.is_valid():
            mesa = form.save()
            messages.success(request, f'{mesa} creada.')
            return redirect('mesas:detalle', pk=mesa.pk)
    else:
        form = MesaForm()
    return render(request, 'mesas/formulario.html', {
        'form': form,
        'encabezado': 'Nueva mesa',
    })


def editar(request, pk):
    mesa = get_object_or_404(Mesa, pk=pk)
    encabezado = f'Editar {mesa}'
    if request.method == 'POST':
        form = MesaForm(request.POST, instance=mesa)
        if form.is_valid():
            mesa = form.save()
            messages.success(request, f'{mesa} actualizada.')
            return redirect('mesas:detalle', pk=mesa.pk)
    else:
        form = MesaForm(instance=mesa)
    return render(request, 'mesas/formulario.html', {
        'form': form,
        'encabezado': encabezado,
        'mesa': mesa,
    })


def eliminar(request, pk):
    mesa = get_object_or_404(Mesa, pk=pk)
    if request.method == 'POST':
        try:
            eliminar_mesa(mesa)
        except ValidationError as error:
            messages.error(request, error.messages[0])
            return redirect('mesas:detalle', pk=pk)
        messages.success(request, f'{mesa} eliminada.')
        return redirect('mesas:lista')
    return render(request, 'mesas/confirmar_baja.html', {'mesa': mesa})