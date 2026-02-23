import numpy_financial as npf
from decimal import Decimal, ROUND_HALF_UP
from datetime import timedelta
from dateutil.relativedelta import relativedelta
from django.dispatch import receiver
from django.db import transaction

from django.db.models.signals import post_save
from django.db import transaction

from .models import Prestamo, Cuota

CENT = Decimal("0.01")


@receiver(post_save, sender=Prestamo)
def generar_tabla_amortizacion(sender, instance, created, **kwargs):
    """
    Signal para generar la tabla de amortización al crear un préstamo.
    Calcula las cuotas y las guarda en la base de datos.
    """
    print("Iniciando generación de tabla de amortización...", instance.tipo_tabla)
    if instance.tipo_tabla == Prestamo.TipoTabla.FRANCESA:
        print("Generando tabla de amortización francesa...")
        generar_tabla_amortizacion_francesa(instance, created, **kwargs)
    if instance.tipo_tabla == Prestamo.TipoTabla.ESPECIAL:
        return


def generar_tabla_amortizacion_francesa(instance: Prestamo, created: bool, **kwargs):
    """Genera la tabla de amortización francesa con cuotas cada 30 días exactos."""
    if not created:
        return

    with transaction.atomic():
        monto = Decimal(instance.monto_inicial).quantize(CENT)
        tasa_mensual = (Decimal(instance.tasa_interes_anual) /
                        Decimal("100")) / Decimal("12")
        plazo = instance.plazo_meses

        cuota = Decimal(
            str(-npf.pmt(float(tasa_mensual), plazo, float(monto)))).quantize(CENT)

        saldo = monto
        cuotas_bulk = []

        for n in range(1, plazo + 1):
            interes = (saldo * tasa_mensual).quantize(CENT,
                                                      rounding=ROUND_HALF_UP)
            capital = (cuota - interes).quantize(CENT, rounding=ROUND_HALF_UP)

            if n == plazo:
                capital = saldo
                cuota = (capital + interes).quantize(CENT)

            fecha_inicio = instance.fecha_inicio + timedelta(days=30 * (n - 1))
            fecha_vencimiento = instance.fecha_inicio + timedelta(days=30 * n)

            cuotas_bulk.append(
                Cuota(
                    prestamo=instance,
                    numero_cuota=n,
                    fecha_inicio=fecha_inicio,
                    fecha_vencimiento=fecha_vencimiento,
                    saldo_inicial=saldo,
                    cuota=cuota,
                    interes_actual=interes,
                    capital_amortizado=capital,
                )
            )

            saldo = (saldo - capital).quantize(CENT)

        Cuota.objects.bulk_create(cuotas_bulk)

        instance.saldo_pendiente = saldo.quantize(CENT)
        instance.save(update_fields=["saldo_pendiente"])
