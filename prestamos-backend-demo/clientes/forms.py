from operator import is_not

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.contrib.auth.models import Group
from .models import Clientes, Identificacion, Fideicomiso, Empresa, ActividadEconomica
from django.contrib.auth.forms import UserChangeForm
from .functions import validaciones


class ClientForm(forms.ModelForm):
    identificacion = forms.CharField(
        label='Cédula o Ruc',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cédula o Ruc'}),
        error_messages={'required': 'Por favor, ingrese una identificación'}
    )

    tipo_identificacion = forms.ModelChoiceField(
        queryset=Identificacion.objects.filter(activo=True),
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Seleccione un tipo de identificación",
        error_messages={'required': 'Por favor, seleccione un tipo de identificación.'},
        label="Tipo de identificación"
    )

    nombre = forms.CharField(
        required=True,
        label='Nombre',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre'}),
        error_messages={'required': 'Por favor, ingrese un Nombre.'}
    )

    apellido = forms.CharField(
        required=True,
        label='Apellido',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido'}),
        error_messages={'required': 'Por favor, ingrese un Apellido.'}
    )

    razon_social = forms.CharField(
        required=True,
        label='Razón social',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Razón social'}),
        error_messages={'required': 'Por favor, ingrese una Razón Social.'}
    )

    correo_electronico = forms.EmailField(
        required=True,
        label='Correo electrónico',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Correo electrónico'}),
        error_messages={'required': 'Por favor, ingrese su correo electrónico.'}
    )

    numero_celular = forms.CharField(
        required=True,
        label='Celular',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Celular'}),
        error_messages={'required': 'Por favor, ingrese su celular.'}
    )

    direccion = forms.CharField(
        label='Dirección',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dirección'}),
        error_messages={'required': 'Por favor, ingrese su Dirección.'}
    )

    fideicomiso = forms.ModelChoiceField(
        queryset=Fideicomiso.objects.all(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Seleccione un fideicomiso",
        error_messages={'required': 'Por favor, seleccione un fideicomiso.'},
        label="Fideicomiso"
    )

    empresa = forms.ModelChoiceField(
        queryset=Empresa.objects.all(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Seleccione una empresa (si aplica)",
        label="Empresa"
    )

    actividad_economica = forms.ModelChoiceField(
        queryset=ActividadEconomica.objects.filter(activo=True),
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Seleccione una actividad económica",
        label="Actividad Económica"
    )

    def clean(self):
        cleaned_data = super().clean()
        numero_celular = cleaned_data.get('numero_celular')
        identificacion = cleaned_data.get('identificacion')
        tipo_identificacion = cleaned_data.get('tipo_identificacion')

        if numero_celular:
            if not numero_celular.isdigit():
                self.add_error('numero_celular', "El número de celular solo debe contener dígitos.")
            elif len(numero_celular) != 10:
                self.add_error('numero_celular', "El número de celular debe tener exactamente 10 dígitos.")

        if identificacion and tipo_identificacion:
            tipo = tipo_identificacion.nombre.lower()
            if tipo == "ruc":
                if len(identificacion) != 13:
                    self.add_error('identificacion',
                                   "La identificación de tipo RUC debe tener exactamente 13 caracteres.")
                elif not validaciones.validar_cedula(identificacion):
                    self.add_error('identificacion', 'El RUC ingresado no es válido.')
            elif tipo == "cedula":
                if len(identificacion) != 10:
                    self.add_error('identificacion',
                                   "La identificación de tipo Cédula debe tener exactamente 10 caracteres.")
                elif not validaciones.validar_cedula(identificacion):
                    self.add_error('identificacion', 'La cédula de identidad ingresada no es válida.')
            else:
                self.add_error('tipo_identificacion', "Tipo de identificación no válido.")

        return cleaned_data

    class Meta:
        model = Clientes
        fields = [
            'tipo_identificacion', 'identificacion', 'nombre', 'apellido', 'razon_social',
            'correo_electronico', 'numero_celular', 'direccion', 'fideicomiso',
            'empresa', 'actividad_economica'
        ]

    class IdentificacionForm(forms.ModelForm):
        class Meta:
            model = Identificacion
            fields = ['nombre', 'activo']


class FideicomisoForm(forms.ModelForm):
    class Meta:
        model = Fideicomiso
        fields = ['razon_social', 'ruc', 'descripcion', 'constituyentes', 'beneficiarios']
        widgets = {
            'razon_social': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Razón Social'}),
            'ruc': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'RUC'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Descripción'}),
            'constituyentes': forms.SelectMultiple(attrs={'class': 'form-control'}),
            'beneficiarios': forms.SelectMultiple(attrs={'class': 'form-control'}),
        }
        labels = {
            'razon_social': 'Razón Social',
            'ruc': 'RUC',
            'descripcion': 'Descripción',
            'constituyentes': 'Constituyentes',
            'beneficiarios': 'Beneficiarios',
        }


class EmpresaForm(forms.ModelForm):
    class Meta:
        model = Empresa
        fields = ['ruc', 'razon_social', 'correo']
        widgets = {
            'ruc': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'RUC'}),
            'razon_social': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Razón Social'}),
            'correo': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Correo'}),
        }


class ActividadEconomicaForm(forms.ModelForm):
    class Meta:
        model = ActividadEconomica
        fields = ['nombre', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de la actividad'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
