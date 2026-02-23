from decimal import Decimal
from datetime import date
from prestamos.models import Cuota
from pagos.services.pago_service import PagoService


from datetime import datetime, date
from decimal import Decimal


class MultiPagoService:
    def __init__(self, prestamo, monto_total, tipo_pago, user, fecha_pago=None, descripcion=None):
        self.prestamo = prestamo
        self.monto_total = Decimal(monto_total)

        if fecha_pago is None:
            self.fecha_pago = date.today()
        elif isinstance(fecha_pago, str):
            try:
                self.fecha_pago = datetime.strptime(
                    fecha_pago, "%Y-%m-%d").date()
            except ValueError:
                raise ValueError(f"Formato de fecha inválido: {fecha_pago}")
        elif isinstance(fecha_pago, date):
            self.fecha_pago = fecha_pago
        else:
            raise TypeError(
                f"fecha_pago debe ser str o date, no {type(fecha_pago)}")

        self.cuotas = list(
            prestamo.cuotas.filter(
                anulada=False, estado__in=["PENDIENTE", "PAGADA PARCIAL"]
            ).order_by("numero_cuota")
        )
        self.descripcion = descripcion
        self.tipo_pago = str(tipo_pago)
        self.user = user

    def aplicar_pago(self):
        restante = self.monto_total

        for cuota in self.cuotas:
            if restante is None:
                return
            if restante <= 0:
                break

            servicio = PagoService(
                prestamo=self.prestamo,
                cuota=cuota,
                monto_pago=restante,
                fecha_pago=self.fecha_pago,
                tipo_pago=self.tipo_pago,
                user=self.user,
            )

            restante = servicio.registrar_pago()
        return restante
