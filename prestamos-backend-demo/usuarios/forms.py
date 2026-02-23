from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit
from django import forms
from django.core.exceptions import ValidationError
from .models import CustomUser
from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.core.exceptions import ValidationError
from django.contrib.auth.models import Group
from .models import CustomUser, Departamento, Cargo
from django.contrib.auth.forms import UserChangeForm
from django.contrib.auth import authenticate
from django.contrib.auth.forms import AuthenticationForm

class CustomUserForm(UserCreationForm):
    cedula_identidad = forms.CharField(
        label='Cédula de identidad', 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cédula de identidad'}), 
        error_messages={'required': 'Por favor, ingrese una cédula de identidad.'}
    )
    
    email = forms.EmailField(
        required=True, 
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Correo Electrónico'}),
        error_messages={'required': 'Por favor, ingrese un correo electrónico.'}
    )

    username = forms.CharField(
        label='Usuario', 
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Usuario'}), 
        error_messages={'required': 'Por favor, ingrese un nombre de usuario.'}
    )

    password1 = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Contraseña'}), 
        error_messages={'required': 'Por favor, ingrese una contraseña.'}
    )

    password2 = forms.CharField(
        label='Confirmar Contraseña',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirmar Contraseña'}),
        error_messages={'required': 'Por favor, confirme su contraseña.'}
    )

    first_name = forms.CharField(
        label='Nombre',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre'}),
        error_messages={'required': 'Por favor, ingrese su nombre.'}
    )

    last_name = forms.CharField(
        label='Apellido',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido'}),
        error_messages={'required': 'Por favor, ingrese su apellido.'}
    )

    cargo = forms.ModelChoiceField(
        queryset=Cargo.objects.all(),
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Seleccione un cargo",
        error_messages={'required': 'Por favor, seleccione un cargo.'},
        label="Cargo"
    )

    departamento = forms.ModelChoiceField(
        queryset=Departamento.objects.all(),
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Seleccione un departamento",
        error_messages={'required': 'Por favor, seleccione un departamento.'},
        label="Departamento"
    )

    groups = forms.ModelChoiceField(
        queryset=Group.objects.all(),
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Seleccione un grupo",
        error_messages={'required': 'Por favor, seleccione un grupo.'},
        label="Grupo"
    )

    class Meta:
        model = CustomUser
        fields = ['cedula_identidad','username', 'email', 'password1', 'password2', 'groups', 'first_name', 'last_name', 'cargo', 'departamento']

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if CustomUser.objects.filter(username=username).exists():
            raise ValidationError("Este nombre de usuario ya está en uso. Elija otro.")
        return username

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])  
        if commit:
            user.save()
        return user

    def __init__(self, *args, **kwargs):
        super(CustomUserForm, self).__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs['class'] = 'form-control'
        self.fields['password2'].widget.attrs['class'] = 'form-control'

class CustomUserEditForm(UserChangeForm):
    password = None
    email = forms.EmailField(
        required=True, 
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Correo Electrónico'}),
        error_messages={'required': 'Por favor, ingrese un correo electrónico.'}
    )

    first_name = forms.CharField(
        label='Nombre',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre'}),
        error_messages={'required': 'Por favor, ingrese su nombre.'}
    )

    last_name = forms.CharField(
        label='Apellido',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido'}),
        error_messages={'required': 'Por favor, ingrese su apellido.'}
    )

    cargo = forms.ModelChoiceField(
        queryset=Cargo.objects.all(),
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Seleccione un cargo",
        error_messages={'required': 'Por favor, seleccione un cargo.'},
        label="Cargo"
    )

    departamento = forms.ModelChoiceField(
        queryset=Departamento.objects.all(),
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'}),
        empty_label="Seleccione un departamento",
        error_messages={'required': 'Por favor, seleccione un departamento.'},
        label="Departamento"
    )

    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(),
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-control'}),
        label="Grupos",
        error_messages={'required': 'Por favor, seleccione al menos un grupo.'}
    )

    class Meta:
        model = CustomUser
        fields = ['email', 'groups', 'first_name', 'last_name', 'cargo', 'departamento']

    

    def __init__(self, *args, **kwargs):
        super(CustomUserEditForm, self).__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
            
class CargoForm(forms.ModelForm):
    class Meta:
        model = Cargo
        fields = ['nombre']
        
    nombre = forms.CharField(
        label='Nombre',
        widget=forms.TextInput(attrs={'class': 'form-control col-md-6', 'placeholder': 'Nombre'}),
        error_messages={'required': 'Por favor, ingrese el nombre del cargo.'}
    )


class DepartamentoForm(forms.ModelForm):
    class Meta:
        model = Departamento
        fields = ['nombre']

    nombre = forms.CharField(
        label='Departamento',
        widget=forms.TextInput(attrs={'class': 'form-control col-md-6', 'placeholder': 'Departamento'}),
        error_messages={'required': 'Por favor, ingrese el nombre del departamento.'}
    )

class CustomLoginForm(forms.Form):
    username = forms.CharField(
        label='Nombre de Usuario',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Introduce tu usuario',
        }),
        error_messages={'required': 'Por favor, ingrese el nombre de usuario.'}

    )
    password = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Introduce tu contraseña',
        }),
        error_messages={'required': 'Por favor, ingrese la contraseña.'}

    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None) 
        self.user_cache = None  
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')

        if username and password:
            self.user_cache = authenticate(request=self.request, username=username, password=password)
            if not self.user_cache:
                raise forms.ValidationError('Las credenciales no son correctas.')
        return cleaned_data

    def get_user(self):
        """Permite que LoginView acceda al usuario autenticado."""
        return self.user_cache

class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Guardar Cambios', css_class='btn btn-dark'))