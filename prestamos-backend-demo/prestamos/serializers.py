from rest_framework import serializers
from .models import Prestamo, Cuota
from datetime import date
from prestamos.services.prestamos import actualizar_prestamo_service
from django.core.exceptions import ValidationError as DjangoValidationError


class CuotaSerializer(serializers.ModelSerializer):
    mostrar_boton = serializers.SerializerMethodField()

    class Meta:
        model = Cuota
        fields = [
            'id',
            'numero_cuota',
            'fecha_inicio',
            'fecha_vencimiento',
            'saldo_inicial',
            'cuota',
            'interes_actual',
            'capital_amortizado',
            'capital_pagado',
            'interes_pagado',
            'penalidad',
            'penalidad_pagado',
            'saldo_pendiente',
            'saldo_pendiente_estimado',
            'estado',
            'mostrar_boton',
            'fecha_ultimo_pago',
        ]

    def get_mostrar_boton(self, obj):
        if not hasattr(self, '_cuota_a_pagar'):
            cuotas = obj.prestamo.cuotas.filter(
                anulada=False).order_by('numero_cuota')
            for cuota in cuotas:
                if cuota.estado in ("PENDIENTE", "PAGADA PARCIAL"):
                    self._cuota_a_pagar = cuota
                    break
            else:
                self._cuota_a_pagar = None 

        return obj == self._cuota_a_pagar

class PrestamoSerializer(serializers.ModelSerializer):
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    tipo_tabla_display = serializers.CharField(source='get_tipo_tabla_display', read_only=True)
    cuotas = serializers.SerializerMethodField()
    saldo_capital = serializers.SerializerMethodField(read_only=True)
    saldo_interes = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Prestamo
        fields = [
            'id', 'cliente', 'id_externo', 'monto_inicial',
            'tasa_interes_anual', 'plazo_meses', 'fecha_inicio',
            'tipo_tabla',
            'estado', 'estado_display',
            'saldo_capital', 'saldo_interes',
            'fecha_fin', 'interes_mora', 'penalidad',
            'regenerar', 'cuotas',
            'tipo_tabla_display',
        ]
        read_only_fields = [
            'id', 'estado', 'estado_display',
            'saldo_capital', 'saldo_interes',
            'fecha_fin', 'penalidad',
            'tipo_tabla_display',
        ]

    def get_saldo_capital(self, obj: Prestamo):
        """
        Capital pendiente acumulado hasta hoy:
        extraído de los valores devueltos por get_valores_acumulados_a_fecha().
        """
        totales = obj.get_valores_acumulados_a_fecha(fecha_pago=date.today())
        return totales.get('capital_vencido')

    def get_saldo_interes(self, obj: Prestamo):
        """
        Interés devengado acumulado hasta hoy:
        extraído de los valores devueltos por get_valores_acumulados_a_fecha().
        """
        totales = obj.get_valores_acumulados_a_fecha(fecha_pago=date.today())
        return totales.get('interes_devengado')

    def validate_id_externo(self, value):
        qs = Prestamo.objects.exclude(
            id=self.instance.id) if self.instance else Prestamo.objects.all()
        if qs.filter(id_externo=value).exists():
            raise serializers.ValidationError(
                "Ya existe un préstamo con este ID externo.")
        return value

    def update(self, instance, validated_data):
        try:
            return actualizar_prestamo_service(instance, validated_data)
        except DjangoValidationError as e:
            raise serializers.ValidationError({"non_field_errors": e.messages})

    def get_cuotas(self, obj):
        cuotas_activas = obj.cuotas.filter(anulada=False).order_by('numero_cuota')
        return CuotaSerializer(cuotas_activas, many=True, context=self.context).data

class PrestamoSerializerCabecera(serializers.ModelSerializer):
    estado_display = serializers.CharField(
        source='get_estado_display', read_only=True)
    tipo_tabla_display = serializers.CharField(
        source='get_tipo_tabla_display', read_only=True)
    saldo_capital = serializers.SerializerMethodField(read_only=True)
    saldo_interes = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Prestamo
        fields = [
            'id', 'cliente', 'id_externo', 'monto_inicial',
            'tasa_interes_anual', 'plazo_meses', 'fecha_inicio',
            'tipo_tabla', 'tipo_tabla_display',
            'estado', 'estado_display',
            'saldo_capital', 'saldo_interes',
            'fecha_fin', 'interes_mora', 'penalidad', 'regenerar'
        ]
        read_only_fields = [
            'id', 'estado', 'estado_display',
            'saldo_capital', 'saldo_interes',
            'penalidad', 'tipo_tabla_display',
        ]

    def get_saldo_capital(self, obj: Prestamo) -> str:
        totales = obj.get_valores_acumulados_a_fecha(fecha_pago=date.today())
        valor = totales.get('capital_vencido', 0)
        return f"{valor:.2f}"

    def get_saldo_interes(self, obj: Prestamo) -> str:
        totales = obj.get_valores_acumulados_a_fecha(fecha_pago=date.today())
        valor = totales.get('interes_devengado', 0)
        return f"{valor:.2f}"
