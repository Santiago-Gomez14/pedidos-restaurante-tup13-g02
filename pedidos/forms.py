from django import forms

from platos.servicios import menu_disponible


class TomaPedidoForm(forms.Form):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.categorias = []
        for nombre_categoria, platos in menu_disponible():
            campos = []
            for plato in platos:
                nombre_campo = f'plato_{plato.pk}'
                self.fields[nombre_campo] = forms.IntegerField(
                    label=f'{plato.nombre} · ${plato.precio}',
                    min_value=0,
                    initial=0,
                    required=False,
                    widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
                )
                campos.append(self[nombre_campo])
            self.categorias.append((nombre_categoria, campos))

    def cantidades(self):
        resultado = {}
        for nombre_campo, cantidad in self.cleaned_data.items():
            plato_id = int(nombre_campo.removeprefix('plato_'))
            resultado[plato_id] = cantidad or 0

        for nombre_campo, valor in self.data.items():
            if nombre_campo.startswith('plato_') and nombre_campo not in self.fields:
                plato_id = nombre_campo.removeprefix('plato_')
                if plato_id.isdigit() and valor.strip().isdigit():
                    resultado[int(plato_id)] = int(valor)
        return resultado
    