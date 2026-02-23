from decimal import Decimal
from django.core.exceptions import ValidationError
from django.db import transaction

from pagos.models import Pagos
from prestamos.models import Cuota, Prestamo


def anular_pago_service(pago_id: int) -> Pagos:
    try:
        pago = Pagos.objects.select_related(
            'cuota', 'prestamo').get(id=pago_id)
    except Pagos.DoesNotExist:
        raise ValidationError("Pago no encontrado.")

    if pago.anulado:
        raise ValidationError("El pago ya fue anulado.")

    cuota = pago.cuota
    prestamo = pago.prestamo

    with transaction.atomic():
        cuota.capital_pagado = (cuota.capital_pagado -
                                pago.capital).quantize(Decimal("0.01"))
        cuota.interes_pagado = (cuota.interes_pagado -
                                pago.interes).quantize(Decimal("0.01"))
        cuota.penalidad_pagado = (cuota.penalidad_pagado -
                                  pago.penalidad).quantize(Decimal("0.01"))

        if cuota.capital_pagado < 0:
            cuota.capital_pagado = Decimal("0.00")
        if cuota.interes_pagado < 0:
            cuota.interes_pagado = Decimal("0.00")
        if cuota.penalidad_pagado < 0:
            cuota.penalidad_pagado = Decimal("0.00")

        cuota.save()

        pago.anulado = True
        pago.save()

    return pago
