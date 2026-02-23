from django.db import models
from django.conf import settings

from prestamos.models import Prestamo, Cuota
from decimal import Decimal


class Pagos(models.Model):
    class TipoPago(models.TextChoices):
        NORMAL = 'NORMAL', 'Normal'
        IDENTIFICADO = 'IDENTIFICADO', 'Identificado'

    prestamo = models.ForeignKey(Prestamo, on_delete=models.SET_NULL, null=True)
    cuota = models.ForeignKey(
        Cuota, related_name='pagos', on_delete=models.SET_NULL, null=True, blank=True
    )
    capital = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    interes = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    penalidad = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fecha = models.DateField()
    descripcion = models.CharField(max_length=255, blank=True, null=True)
    anulado = models.BooleanField(default=False)

    tipo_pago = models.CharField(
        max_length=15,
        choices=TipoPago.choices,
        default=TipoPago.NORMAL
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)
    creado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="pagos_creados"
    )
    modificado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="pagos_modificados"
    )

    def __str__(self):
        total = self.capital + self.interes + self.penalidad
        return f"Pago {self.id} - {self.fecha} - ${total}"
    
    
    
    
