from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import NoReverseMatch, reverse

from mesas.forms import ElementoForm, MesaForm, UbicarForm
from mesas.models import PLANO_ALTO, PLANO_ANCHO, ElementoPlano, Mesa
from mesas.plano import estado_de, mesas_del_plano
from mesas.servicios import (
    agregar_elemento,
    buscar_lugar_para,
    cambiar_forma,
    eliminar_mesa,
    girar_elemento,
    liberar_mesa,
    mover,
    redimensionar_elemento,
    ubicar_clientes,
)


def lista(request):
    mesas = Mesa.objects.all()
    return render(request, 'mesas/lista.html', {'mesas': mesas})


def detalle(request, pk):
    mesa = get_object_or_404(Mesa, pk=pk)
    return render(request, 'mesas/detalle.html', {
        'mesa': mesa,
        'url_tomar_pedido': _url_tomar_pedido(mesa) if mesa.estado == 'ocupada' else None,
    })


def crear(request):
    if request.method == 'POST':
        form = MesaForm(request.POST)
        if form.is_valid():
            mesa = form.save()
            messages.success(request, f'{mesa} creada.')
            if not mesa.en_plano:
                messages.warning(
                    request,
                    f'El plano está lleno: la {mesa} quedó sin lugar. '
                    'Hacé espacio y ubicala desde Armar salón.',
                )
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

# --- Plano del salón ---------------------------------------------------------

def _url_tomar_pedido(mesa):
    """Link a la pantalla de Pedidos para esta mesa, si Pedidos ya la tiene."""
    try:
        return reverse('pedidos:crear') + f'?mesa={mesa.pk}'
    except NoReverseMatch:
        return None


def _contexto_plano(request, modo):
    mesas = Mesa.objects.all()
    elementos = ElementoPlano.objects.all()
    mesa_elegida = None
    elemento_elegido = None
    if request.GET.get('mesa', '').isdigit():
        mesa_elegida = mesas.filter(pk=request.GET['mesa']).first()
    elif request.GET.get('elemento', '').isdigit():
        elemento_elegido = elementos.filter(pk=request.GET['elemento']).first()
    return {
        'modo': modo,
        'mesas_plano': mesas_del_plano(mesas, mesa_elegida),
        'mesas_sin_lugar': [m for m in mesas if not m.en_plano],
        'elementos': elementos,
        'mesa_elegida': mesa_elegida,
        'estado_elegida': estado_de(mesa_elegida) if mesa_elegida else None,
        'elemento_elegido': elemento_elegido,
        'cantidad_libres': sum(1 for m in mesas if estado_de(m) == 'libre'),
        'cantidad_ocupadas': sum(1 for m in mesas if estado_de(m) == 'ocupada'),
        'cantidad_cerradas': sum(1 for m in mesas if estado_de(m) == 'cerrada'),
        'plano_ancho': PLANO_ANCHO,
        'plano_alto': PLANO_ALTO,
    }


def plano(request):
    contexto = _contexto_plano(request, 'servicio')
    mesa = contexto['mesa_elegida']
    if mesa and contexto['estado_elegida'] == 'libre':
        contexto['form'] = UbicarForm()
    if mesa and contexto['estado_elegida'] == 'ocupada':
        contexto['url_tomar_pedido'] = _url_tomar_pedido(mesa)
    return render(request, 'mesas/plano.html', contexto)


def ubicar(request, pk):
    mesa = get_object_or_404(Mesa, pk=pk)
    if request.method != 'POST':
        return redirect(f"{reverse('mesas:plano')}?mesa={mesa.pk}")
    form = UbicarForm(request.POST)
    if form.is_valid():
        try:
            ubicar_clientes(mesa, form.cleaned_data['personas'], form.cleaned_data['sillas_extra'])
        except ValidationError as error:
            messages.error(request, error.messages[0])
        else:
            # Sentar a los clientes y tomar el pedido son dos momentos distintos:
            # se vuelve al plano con la mesa elegida, y "Tomar pedido" queda a mano
            # para cuando el grupo esté listo.
            messages.success(request, f'Clientes ubicados en la {mesa}.')
    else:
        for errores in form.errors.values():
            messages.error(request, errores[0])
    return redirect(f"{reverse('mesas:plano')}?mesa={mesa.pk}")


def liberar(request, pk):
    mesa = get_object_or_404(Mesa, pk=pk)
    if request.method == 'POST':
        liberar_mesa(mesa)
        messages.success(request, f'La {mesa} quedó libre.')
    return redirect(f"{reverse('mesas:plano')}?mesa={mesa.pk}")


def armar(request):
    contexto = _contexto_plano(request, 'armar')
    contexto['form_elemento'] = ElementoForm()
    contexto['formas'] = Mesa.FORMAS
    return render(request, 'mesas/plano.html', contexto)


def armar_mesa(request, pk):
    mesa = get_object_or_404(Mesa, pk=pk)
    if request.method == 'POST':
        accion = request.POST.get('accion', '')
        try:
            if accion == 'buscar-lugar':
                buscar_lugar_para(mesa)
                messages.success(request, f'La {mesa} ya tiene lugar en el plano.')
            elif accion.startswith('forma-'):
                cambiar_forma(mesa, accion.removeprefix('forma-'))
            else:
                mover(mesa, accion)
        except ValidationError as error:
            messages.error(request, error.messages[0])
    return redirect(f"{reverse('mesas:armar')}?mesa={mesa.pk}")


def armar_elemento(request, pk):
    elemento = get_object_or_404(ElementoPlano, pk=pk)
    if request.method != 'POST':
        return redirect(f"{reverse('mesas:armar')}?elemento={elemento.pk}")
    accion = request.POST.get('accion', '')
    try:
        if accion == 'quitar':
            elemento.delete()
            messages.success(request, f'{elemento} quitado del plano.')
            return redirect('mesas:armar')
        if accion == 'agrandar':
            redimensionar_elemento(elemento, 40)
        elif accion == 'achicar':
            redimensionar_elemento(elemento, -40)
        elif accion == 'girar':
            girar_elemento(elemento)
        else:
            mover(elemento, accion)
    except ValidationError as error:
        messages.error(request, error.messages[0])
    return redirect(f"{reverse('mesas:armar')}?elemento={elemento.pk}")


def nuevo_elemento(request):
    if request.method == 'POST':
        form = ElementoForm(request.POST)
        if form.is_valid():
            elemento = agregar_elemento(form.cleaned_data['tipo'])
            messages.success(request, f'{elemento} agregado. Movelo con las flechas.')
            return redirect(f"{reverse('mesas:armar')}?elemento={elemento.pk}")
        messages.error(request, 'Elegí qué querés agregar.')
    return redirect('mesas:armar')
