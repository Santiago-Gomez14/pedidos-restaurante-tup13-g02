from django import forms

from mesas.models import Mesa


class MesaForm(forms.ModelForm):
    class Meta:
        model = Mesa
        fields = ['numero', 'capacidad', 'abierta']
        widgets = {
            'numero': forms.NumberInput(attrs={'class': 'form-control'}),
            'capacidad': forms.NumberInput(attrs={'class': 'form-control'}),
            'abierta': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }