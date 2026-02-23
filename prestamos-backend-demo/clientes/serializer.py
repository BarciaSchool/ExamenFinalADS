from rest_framework import serializers
from .models import Clientes
from clientes.models import Identificacion, Empresa, ActividadEconomica, Fideicomiso
from .functions.validaciones import validar_cedula


class IdentificacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Identificacion
        fields = ['id', 'nombre', 'activo']


class EmpresaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Empresa
        fields = ['id', 'ruc', 'razon_social', 'correo']


class ActividadEconomicaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActividadEconomica
        fields = ['id', 'nombre', 'activo']

class ClienteInLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Clientes
        fields = [
            "id",
            "identificacion",
            "nombre",
            "apellido",
            "razon_social",
            "correo_electronico",
            "numero_celular",
            "direccion",
            "constituyente",
            "constituyente_adhente",      
            "constituyente_beneficiario",
        ]
   
class ClienteLiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Clientes
        fields = ["id", "nombre", "apellido"]    
        
class FideicomisoSerializer(serializers.ModelSerializer):
    constituyentes = serializers.SerializerMethodField()
    adherentes = serializers.SerializerMethodField()
    beneficiarios = serializers.SerializerMethodField()

    class Meta:
        model = Fideicomiso
        fields = [
            "id",
            "razon_social",
            "ruc",
            "descripcion",
            "fecha_creacion",
            "constituyentes",
            "adherentes",
            "beneficiarios",
        ]
        read_only_fields = ["fecha_creacion"]

    def _serialize_clientes(self, clientes_qs_or_list):
        return ClienteInLineSerializer(clientes_qs_or_list, many=True).data

    def get_constituyentes(self, obj: Fideicomiso):
        clientes = getattr(obj, "constituyentes_prefetched", None)
        if clientes is None:
            clientes = obj.clientes.filter(constituyente=True)
        return self._serialize_clientes(clientes)

    def get_adherentes(self, obj: Fideicomiso):
        clientes = getattr(obj, "adherentes_prefetched", None)
        if clientes is None:
            clientes = obj.clientes.filter(constituyente_adhente=True)  
        return self._serialize_clientes(clientes)

    def get_beneficiarios(self, obj: Fideicomiso):
        clientes = getattr(obj, "beneficiarios_prefetched", None)
        if clientes is None:
            clientes = obj.clientes.filter(constituyente_beneficiario=True)
        return self._serialize_clientes(clientes)

class FideicomisoInLineSerializer(serializers.ModelSerializer):

    class Meta:
        model = Fideicomiso
        fields = [
            "id",
            "razon_social",
            "ruc",
            "descripcion",
            "fecha_creacion",
        ]
        read_only_fields = ["fecha_creacion"]



class ClienteSerializer(serializers.ModelSerializer):
    fideicomiso_id = serializers.PrimaryKeyRelatedField(
        queryset=Fideicomiso.objects.all(),
        source='fideicomiso',
        write_only=True
    )
    fideicomiso = FideicomisoInLineSerializer(read_only=True)

    class Meta:
        model = Clientes
        fields = [
            'id',
            'identificacion',
            'fideicomiso_id',
            'fideicomiso',
            'nombre',
            'apellido',
            'razon_social',
            'correo_electronico',
            'numero_celular',
            'direccion',
            'tipo_identificacion',
            'empresa',
            'actividad_economica',
            'constituyente',
            'constituyente_adhente',
            'constituyente_beneficiario',
        ]

    def validate_identificacion(self, value):
        if not validar_cedula(value):
            raise serializers.ValidationError(
                "La cédula o RUC ingresado no es válido.")
        return value

    def validate_numero_celular(self, value):
        if not value.isdigit():
            raise serializers.ValidationError(
                "El número de celular debe contener solo dígitos.")
        if len(value) < 9:
            raise serializers.ValidationError(
                "El número de celular debe tener al menos 9 dígitos.")
        return value

    def validate_correo_electronico(self, value):
        if self.instance and self.instance.correo_electronico == value:
            return value
        if Clientes.objects.filter(correo_electronico=value).exists():
            raise serializers.ValidationError(
                "Este correo ya está registrado.")
        return value

