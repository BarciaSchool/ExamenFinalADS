from django import forms
from .models import Prestamo


class PrestamoForm(forms.ModelForm):
    class Meta:
        model = Prestamo
        fields = [
            'cliente',
            'monto_inicial',
            'tasa_interes_anual',
            'plazo_meses',
            'fecha_inicio',
            'id_externo',
        ]
        widgets = {
            'fecha_inicio': forms.DateInput(attrs={'type': 'date'}),
        }
        labels = {
            'cliente': 'Cliente',
            'monto_inicial': 'Monto inicial del préstamo',
            'tasa_interes_anual': 'Tasa de interés anual (%)',
            'plazo_meses': 'Plazo (en meses)',
            'fecha_inicio': 'Fecha de inicio',
            'id_externo': 'ID Externo',
        }
