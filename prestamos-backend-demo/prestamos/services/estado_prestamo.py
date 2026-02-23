from decimal import Decimal
from pagos.models import Pagos
from prestamos.models import Prestamo, Cuota
from prestamos.utils import get_penalidad_generada_entre


class PrestamoEstadoService:
    @staticmethod
    def get_pagos_realizados_hasta_fecha(prestamo: Prestamo, fecha_corte):
        pagos = Pagos.objects.filter(prestamo=prestamo, fecha__lte=fecha_corte)
        total_capital = sum(p.capital for p in pagos)
        total_interes = sum(p.interes for p in pagos)
        total_penalidad = sum(p.penalidad for p in pagos)

        return {
            "total_capital_pagado": total_capital,
            "total_interes_pagado": total_interes,
            "total_penalidad_pagada": total_penalidad
        }

    @staticmethod
    def get_cuotas_vencidas(prestamo: Prestamo, fecha_corte):
        return prestamo.cuotas.filter(anulada=False,fecha_vencimiento__lte=fecha_corte)

    @staticmethod
    def get_diferencias_amortizado_vs_pagado(cuota: Cuota, fecha_corte):
        capital_pagado = sum(
            p.capital for p in cuota.pagos.filter(fecha__lte=fecha_corte))
        interes_pagado = sum(
            p.interes for p in cuota.pagos.filter(fecha__lte=fecha_corte))
        penalidad_pagada = sum(
            p.penalidad for p in cuota.pagos.filter(fecha__lte=fecha_corte))

        diferencia_capital = max(
            cuota.capital_amortizado - capital_pagado, Decimal("0.00"))
        diferencia_interes = max(
            cuota.interes_actual - interes_pagado, Decimal("0.00"))

        mora_generada = get_penalidad_generada_entre(
            cuota, cuota.fecha_vencimiento, fecha_corte)
        diferencia_mora = max(
            mora_generada - penalidad_pagada, Decimal("0.00"))

        return {
            "capital_pendiente": diferencia_capital,
            "interes_pendiente": diferencia_interes,
            "mora_pendiente": diferencia_mora
        }

    @staticmethod
    def get_saldos_a_fecha(prestamo: Prestamo, fecha_corte):
        cuotas_vencidas = PrestamoEstadoService.get_cuotas_vencidas(
            prestamo, fecha_corte)

        capital_total = Decimal("0.00")
        interes_total = Decimal("0.00")
        mora_total = Decimal("0.00")

        for cuota in cuotas_vencidas:
            diferencias = PrestamoEstadoService.get_diferencias_amortizado_vs_pagado(
                cuota, fecha_corte)
            capital_total += diferencias["capital_pendiente"]
            interes_total += diferencias["interes_pendiente"]
            mora_total += diferencias["mora_pendiente"]

        return {
            "capital_a_fecha": capital_total.quantize(Decimal("0.01")),
            "interes_a_fecha": interes_total.quantize(Decimal("0.01")),
            "mora_a_fecha": mora_total.quantize(Decimal("0.01"))
        }
