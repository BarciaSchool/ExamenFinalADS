from djoser.serializers import UserCreateSerializer, UserSerializer as DjoserUserSerializer
from .models import CustomUser
from .models import Cargo, Departamento
from rest_framework import serializers


class CargoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cargo
        fields = ['id', 'nombre']


class DepartamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Departamento
        fields = ['id', 'nombre']


class CustomUserCreateSerializer(UserCreateSerializer):
    ROLE_CHOICES = [
        ('viewer', 'Viewer'),
        ('admin', 'Admin'),
        ('contador', 'Contador'),
        ('negocios', 'Negocios'),
    ]

    first_name = serializers.CharField()
    last_name = serializers.CharField()
    cedula_identidad = serializers.CharField()
    cargo = serializers.PrimaryKeyRelatedField(queryset=Cargo.objects.all())
    departamento = serializers.PrimaryKeyRelatedField(queryset=Departamento.objects.all())
    role = serializers.ChoiceField(choices=ROLE_CHOICES)

    class Meta(UserCreateSerializer.Meta):
        model = CustomUser
        fields = (
            'username', 'email', 'password',
            'first_name', 'last_name',
            'cedula_identidad', 'cargo', 'departamento',
            'role',
        )

    def create(self, validated_data):
        print("\n\n--- Datos recibidos en serializer ---")
        for k, v in validated_data.items():
            print(f"{k}: {v}")
        print("--- Fin de datos ---\n\n")

        user = CustomUser.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            cedula_identidad=validated_data.get('cedula_identidad'),
            cargo=validated_data.get('cargo'),
            departamento=validated_data.get('departamento'),
            role=validated_data.get('role', 'viewer'),
        )
        return user


class CustomUserSerializer(DjoserUserSerializer):
    ROLE_CHOICES = [
        ('viewer', 'Viewer'),
        ('admin', 'Admin'),
        ('contador', 'Contador'),
        ('negocios', 'Negocios'),
    ]
    cedula_identidad = serializers.CharField()
    cargo = serializers.PrimaryKeyRelatedField(
        queryset=Cargo.objects.all(),
        allow_null=True,
        required=False
    )
    departamento = serializers.PrimaryKeyRelatedField(
        queryset=Departamento.objects.all(),
        allow_null=True,
        required=False
    )
    role = serializers.ChoiceField(choices=ROLE_CHOICES)

    class Meta(DjoserUserSerializer.Meta):
        model = CustomUser
        fields = (
            'id', 'username', 'email',
            'first_name', 'last_name',
            'cedula_identidad', 'cargo', 'departamento',
            'role',
        )
