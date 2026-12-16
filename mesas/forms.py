from django import forms

from mesas.models import ElementoPlano, Mesa


class MesaForm(forms.ModelForm):
    class Meta:
        model = Mesa
        fields = ['numero', 'capacidad', 'forma', 'abierta']
        widgets = {
            'numero': forms.NumberInput(attrs={'class': 'form-control'}),
            'capacidad': forms.NumberInput(attrs={'class': 'form-control'}),
            'forma': forms.Select(attrs={'class': 'form-select'}),
            'abierta': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class UbicarForm(forms.Form):
    personas = forms.IntegerField(
        label='¿Cuántas personas llegaron?',
        min_value=1,
        initial=2,
        widget=forms.NumberInput(attrs={'class': 'form-control form-control-lg'}),
    )
    sillas_extra = forms.IntegerField(
        label='Sillas extra',
        min_value=0,
        max_value=Mesa.MAX_SILLAS_EXTRA,
        initial=0,
        widget=forms.NumberInput(attrs={'class': 'form-control form-control-lg'}),
    )


class ElementoForm(forms.Form):
    tipo = forms.ChoiceField(
        label='Agregar al plano',
        choices=ElementoPlano.TIPOS,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
