from rest_framework import serializers
from .models import Pagos
from prestamos.models import Prestamo, Cuota


class PrestamoMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prestamo
        fields = ['id', 'cliente', 'monto_inicial', 'id_externo']


class CuotaMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cuota
        fields = ['id', 'numero_cuota', 'fecha_vencimiento', 'saldo_pendiente']


class PagoSerializer(serializers.ModelSerializer):
    prestamo = PrestamoMiniSerializer(read_only=True)
    cuota = CuotaMiniSerializer(read_only=True)

    creado_por = serializers.StringRelatedField(read_only=True)
    modificado_por = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Pagos
        fields = [
            'id',
            'prestamo',
            'cuota',
            'capital',
            'interes',
            'penalidad',
            'fecha',
            'descripcion',
            'tipo_pago',
            'fecha_creacion',
            'fecha_modificacion',
            'creado_por',
            'modificado_por',
        ]
        read_only_fields = [
            'id',
            'prestamo',
            'cuota',
            'capital',
            'interes',
            'penalidad',
            'fecha',
            'asientos',
            'fecha_creacion',
            'fecha_modificacion',
            'creado_por',
            'modificado_por',
        ]
