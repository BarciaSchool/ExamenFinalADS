from decimal import Decimal
from datetime import datetime
import traceback
from django.shortcuts import get_object_or_404
from prestamos.models import Cuota, Prestamo
from .pago_service import PagoService
from .multipago_service import MultiPagoService
from ..models import Pagos


def procesar_registro_pago(prestamo_id, cuota_id, post_data, user=None):
    """
    Procesa el registro de un pago individual.
    """
    try:
        monto = Decimal(post_data.get("monto", "0"))
        if monto <= 0:
            return (False, "El monto debe ser mayor a cero.")
    except Exception:
        return (False, "El monto ingresado es inválido.")

    try:
        fecha_pago_str = post_data.get("fecha", "")
        fecha_pago = datetime.strptime(fecha_pago_str, "%Y-%m-%d").date()
    except Exception:
        return (False, "La fecha ingresada no es válida.")

    try:
        cuota = get_object_or_404(Cuota, id=cuota_id, prestamo_id=prestamo_id)
        prestamo = cuota.prestamo

        servicio_pago = PagoService(
            prestamo=prestamo,
            cuota=cuota,
            monto_pago=monto,
            fecha_pago=fecha_pago,
            user=user,
            tipo_pago=post_data.get("tipo_pago", Pagos.TipoPago.NORMAL),
            descripcion=post_data.get("descripcion", ""),
        )
        servicio_pago.registrar_pago()
    except Exception as e:
        traceback.print_exc()
        return (False, f"No se pudo registrar el pago: {str(e)}")

    return (True, f"El pago por {monto} se registró correctamente.")


def procesar_pago_masivo(prestamo_id, post_data, user=None):
    """
    Procesa un pago masivo para todas las cuotas pendientes del préstamo.
    """
    try:
        descripcion = post_data.get("descripcion", "")
        if not descripcion:
            return (False, "Debe ingresar una descripción")
    except Exception:
        return (False, "Descripción inválida.")

    try:
        monto = Decimal(post_data.get("monto", "0"))
        if monto <= 0:
            return (False, "El monto debe ser mayor a cero.")
    except Exception:
        return (False, "El monto ingresado es inválido.")

    try:
        fecha_pago_str = post_data.get("fecha", "")
        fecha_pago = datetime.strptime(fecha_pago_str, "%Y-%m-%d").date()
    except Exception:
        return (False, "La fecha ingresada no es válida.")

    tipo_pago = str(post_data.get("tipo_pago", Pagos.TipoPago.NORMAL)).upper()
    if tipo_pago not in Pagos.TipoPago.values:
        return (False, f"Tipo de pago inválido. Opciones: {list(Pagos.TipoPago.values)}")

    try:
        prestamo = get_object_or_404(Prestamo, id=prestamo_id)

        servicio_masivo = MultiPagoService(
            prestamo=prestamo,
            monto_total=monto,
            fecha_pago=fecha_pago,
            descripcion=descripcion,
            tipo_pago=tipo_pago,
            user=user,
        )
        sobrante = servicio_masivo.aplicar_pago()
    except Exception as e:
        traceback.print_exc()
        return (False, f"No se pudo registrar el pago masivo: {str(e)}")

    return (True, f"Pago aplicado correctamente. Sobrante: ${sobrante}")
