from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from .forms import PlatoForm
from .models import Plato

def lista_platos(request):
    platos = Plato.objects.all().order_by('categoria', 'nombre')
    categoria = request.GET.get('categoria', '')
    busqueda = request.GET.get('q', '').strip()

    if categoria:
        platos = platos.filter(categoria=categoria)
    if busqueda:
        platos = platos.filter(nombre__icontains=busqueda)

    categorias = Plato._meta.get_field('categoria').choices
    return render(request, 'platos/lista_platos.html', {
        'platos': platos,
        'categorias': categorias,
        'categoria_seleccionada': categoria,
        'busqueda': busqueda,
    })

def crar_plato(request):
    if request.method == 'POST':
        form = PlatoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Plato creado correctamente. ')
            return redirect('platos:listas')

    else:
        form = PlatoForm()

    return render(request, 'platos/form_plato.html',{
        'form':form,
        'titulo': 'Nuevo plato',
    })

def editar_plato(request, plato_id):
    plato = get_object_or_404(Plato, id=plato_id)
    if request.method == 'POST':
        form = PlatoForm(request.POST, instance=plato)
        if form.is_valid():
            form.save()
            messages.success(request, 'Plato actualizado correctamente.')
            return redirect('platos:lista')
    else:
        form = PlatoForm(instance=plato)

    return render(request, 'platos/form_plato.html', {
        'form': form,
        'titulo': f'Editar: {plato.nombre}',
    })


def toggle_activo_plato(request, plato_id):
    if request.method == 'POST':
        plato = get_object_or_404(Plato, id=plato_id)
        plato.activo = not plato.activo
        plato.save(update_fields=['activo'])
        estado = 'activado' if plato.activo else 'desactivado'
        messages.info(request, f'El plato "{plato.nombre}" fue {estado}.')
    return redirect('platos:lista')