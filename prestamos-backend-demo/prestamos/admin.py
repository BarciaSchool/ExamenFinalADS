from django.contrib import admin
from .models import Prestamo, Cuota


@admin.register(Prestamo)
class PrestamoAdmin(admin.ModelAdmin):
    list_display = (
        "id", "cliente", "monto_inicial", "tasa_interes_anual",
        "plazo_meses", "fecha_inicio", "estado", "tipo_tabla",
        "saldo_pendiente", "fecha_fin"
    )
    list_filter = ("estado", "tipo_tabla", "fecha_inicio", "fecha_fin","cliente__fideicomiso")
    search_fields = ("id_externo", "cliente__nombre")
    ordering = ("-fecha_inicio",)
    date_hierarchy = "fecha_inicio"


@admin.register(Cuota)
class CuotaAdmin(admin.ModelAdmin):
    list_display = (
        "numero_cuota", "prestamo", "fecha_inicio", "fecha_vencimiento",
        "saldo_inicial", "cuota", "interes_actual", "capital_amortizado",
        "estado", "anulada"
    )
    list_filter = ("estado", "fecha_vencimiento", "anulada","prestamo__id_externo")
    search_fields = ("id_externo", "prestamo__id_externo",
                     "prestamo__cliente__nombre")
    ordering = ("prestamo", "numero_cuota")
    date_hierarchy = "fecha_vencimiento"
