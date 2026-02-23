from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit
from .models import Pagos

class PagosForm(forms.ModelForm):
    class Meta:
        model = Pagos
        fields = ['prestamo', 'cuota', 'capital', 'interes', 'penalidad', 'fecha']

    def __init__(self, *args, **kwargs):
        super(PagosForm, self).__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Guardar Pago'))
