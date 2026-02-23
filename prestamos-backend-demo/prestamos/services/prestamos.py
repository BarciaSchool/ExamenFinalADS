from decimal import Decimal
from django.db import transaction
from django.core.exceptions import ValidationError

from prestamos.models import Prestamo, Cuota


def actualizar_prestamo_service(instance: Prestamo, validated_data):
    with transaction.atomic():
        for field, value in validated_data.items():
            setattr(instance, field, value)

        instance.save()
        return instance
