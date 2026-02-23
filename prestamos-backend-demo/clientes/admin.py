from django.contrib import admin
from .models import Clientes,Identificacion, Empresa, ActividadEconomica
# Register your models here.
@admin.register(Clientes)
class ClientesAdmin(admin.ModelAdmin):
    list_display = ('identificacion', 'nombre', 'apellido', 'correo_electronico') 
admin.site.register(Identificacion)

@admin.register(Empresa)
class EmpresaAdmin(admin.ModelAdmin):
    list_display = ('razon_social', 'ruc', 'correo')
    search_fields = ('razon_social', 'ruc')
    list_per_page = 20


@admin.register(ActividadEconomica)
class ActividadEconomicaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'activo')
    search_fields = ('nombre',)
    list_filter = ('activo',)
    list_per_page = 20