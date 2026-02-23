from .models import Pagos, Prestamo, Cuota
from import_export import fields, resources
from import_export import resources, fields, widgets
from import_export.results import RowResult
from decimal import Decimal, InvalidOperation
import datetime
from prestamos.models import Cuota, Prestamo
from .services.import_service import procesar_registro_pago
from .utils.functions import aplicar_pago_cuota
from decimal import Decimal
from django.db import transaction


date_formats = ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%d/%m/%y', '%d-%m-%y']


class FlexibleDateWidget:
    """
    Widget que limpia múltiples formatos de fecha y renderiza en YYYY-MM-DD.
    """

    def __init__(self, formats=None):
        self.formats = formats or date_formats

    def clean(self, value, row=None, *args, **kwargs):
        if not value:
            return None
        for fmt in self.formats:
            try:
                return datetime.datetime.strptime(value, fmt).date()
            except (ValueError, TypeError):
                continue
        raise ValueError(
            f"No se pudo parsear fecha '{value}' con formatos {self.formats}")

    def render(self, value, obj=None):
        if not value:
            return ''
        return value.strftime('%Y-%m-%d')


class PagoResource(resources.ModelResource):
    id_externo = fields.Field(column_name='id_externo')
    cuota = fields.Field(column_name='cuota', attribute='cuota')
    capital = fields.Field(column_name='capital', attribute='capital')
    interes = fields.Field(column_name='interes', attribute='interes')
    mora = fields.Field(column_name='mora', attribute='penalidad')
    fecha_pago = fields.Field(
        column_name='fecha_pago',
        attribute='fecha',
        widget=FlexibleDateWidget()
    )
    tipo_pago = fields.Field(
        column_name='tipo_pago',
        attribute='tipo_pago'
    )
    periodo = fields.Field(
        column_name='periodo',
    )
    descripcion = fields.Field( 
        column_name='descripcion',
    )

    class Meta:
        model = Pagos
        fields = (
            'id_externo',
            'cuota',
            'capital',
            'interes',
            'mora',
            'fecha_pago',
            'tipo_pago',
            'periodo',
            'descripcion',
        )

    def import_row(self, row, instance_loader, **kwargs):
        row_result = RowResult()

        id_externo = row.get('id_externo')
        if not id_externo:
            row_result.errors.append("El campo id_externo es obligatorio.")
            return row_result

        try:
            prestamo = Prestamo.objects.get(id_externo=id_externo)
        except Prestamo.DoesNotExist:
            row_result.errors.append(
                f"No se encontró un préstamo con id_externo {id_externo}."
            )
            return row_result

        try:
            tipo_tabla = prestamo.tipo_tabla
            if tipo_tabla == Prestamo.TipoTabla.ESPECIAL:
                row_result.errors.append(
                    "El tipo de tabla es ESPECIAL, utilice el botón de Importar T.E."
                )
        except Prestamo.DoesNotExist:
            row_result.errors.append(
                f"No se encontró un préstamo con id_externo {id_externo}."
            )
            return row_result

        try:
            cuota_number = int(row.get('cuota'))
            cuota_obj = prestamo.cuotas.get(numero_cuota=cuota_number)
        except Exception:
            row_result.errors.append("Error al obtener la cuota.")
            return row_result

        if cuota_obj.estado == Cuota.Estado.PAGADA:
            row_result.errors.append(
                f"La cuota #{cuota_obj.numero_cuota} del préstamo {prestamo.id_externo} ya fue pagada."
            )
            return row_result

        try:
            capital = Decimal(row.get('capital'))
            interes = Decimal(row.get('interes'))
            mora = Decimal(row.get('mora'))
        except (InvalidOperation, TypeError):
            row_result.errors.append("Error en la conversión de los montos.")
            return row_result

        monto = capital + interes + mora
        if monto <= 0:
            row_result.errors.append("El monto resultante debe ser mayor a cero.")
            return row_result

        try:
            fecha_pago = self.fields['fecha_pago'].widget.clean(row.get('fecha_pago'))
        except Exception as e:
            row_result.errors.append(f"El formato de la fecha es inválido: {e}")
            return row_result

        tipo_pago_str = row.get('tipo_pago', '').upper().strip()
        if tipo_pago_str not in [Pagos.TipoPago.NORMAL, Pagos.TipoPago.IDENTIFICADO]:
            row_result.errors.append(
                f"El tipo de pago '{tipo_pago_str}' no es válido. Use NORMAL o IDENTIFICADO."
            )
            return row_result

        periodo_id = row.get('periodo')
        if not periodo_id:
            row_result.errors.append("El campo periodo es obligatorio.")
            return row_result

        try:
            periodo_obj = Periodo.objects.get(anio=periodo_id, fideicomiso = prestamo.cliente.fideicomiso)
        except Periodo.DoesNotExist:
            row_result.errors.append(f"No se encontró un periodo con el año {periodo_id}.")
            return row_result

        post_data = {
            "monto": str(monto),
            "capital": str(capital),
            "interes": str(interes),
            "mora": str(mora),
            "fecha": fecha_pago.isoformat(),
            "tipo_pago": tipo_pago_str,
            "periodo": periodo_obj,
            "descripcion": row.get('descripcion', '').strip(),
        }

        user = kwargs.get('user')
        if user and user.is_authenticated:
            post_data["creado_por"] = user.id
            post_data["modificado_por"] = user.id

        exito, mensaje = procesar_registro_pago(
            prestamo.pk, cuota_obj.pk, post_data, user
        )
        if not exito:
            row_result.errors.append(mensaje)
        else:
            row_result.import_type = RowResult.IMPORT_TYPE_NEW

        return row_result


class PagoResourceNoValidate(resources.ModelResource):
    id_externo = fields.Field(column_name='id_externo')
    cuota = fields.Field(column_name='cuota', attribute='cuota')
    capital = fields.Field(column_name='capital', attribute='capital')
    interes = fields.Field(column_name='interes', attribute='interes')
    mora = fields.Field(column_name='mora', attribute='penalidad')
    fecha_pago = fields.Field(
        column_name='fecha_pago',
        attribute='fecha',
        widget=FlexibleDateWidget()
    )
    tipo_pago = fields.Field(
        column_name='tipo_pago',
        attribute='tipo_pago'
    )
    periodo = fields.Field(
        column_name='periodo',
    )

    class Meta:
        model = Pagos
        fields = (
            'id_externo',
            'cuota',
            'capital',
            'interes',
            'mora',
            'fecha_pago',
            'tipo_pago',
            'periodo',
        )

    def import_row(self, row, instance_loader, **kwargs):
        row_result = RowResult()

        id_externo = row.get('id_externo')
        if not id_externo:
            row_result.errors.append("El campo id_externo es obligatorio.")
            return row_result

        try:
            prestamo = Prestamo.objects.get(id_externo=id_externo)
        except Prestamo.DoesNotExist:
            row_result.errors.append(
                f"No se encontró un préstamo con id_externo {id_externo}.")
            return row_result
        
        try:
            tipo_tabla = prestamo.tipo_tabla
            if tipo_tabla != Prestamo.TipoTabla.ESPECIAL:
                row_result.errors.append(
                    "El tipo de tabla DEBE SER ESPECIAL."
                )
        except Prestamo.DoesNotExist:
            row_result.errors.append(
                f"No se encontró un préstamo con id_externo {id_externo}."
            )
            return row_result
        
        try:
            cuota_number = int(row.get('cuota'))
            cuota_obj = prestamo.cuotas.get(numero_cuota=cuota_number)
        except Exception:
            row_result.errors.append("Error al obtener la cuota.")
            return row_result

        if cuota_obj.estado == Cuota.Estado.PAGADA:
            row_result.errors.append(
                f"La cuota #{cuota_obj.numero_cuota} del préstamo {prestamo.id_externo} ya fue pagada."
            )
            return row_result

        try:
            capital = Decimal(row.get('capital'))
            interes = Decimal(row.get('interes'))
            mora = Decimal(row.get('mora'))
        except (InvalidOperation, TypeError):
            row_result.errors.append("Error en la conversión de los montos.")
            return row_result

        monto = capital + interes + mora
        if monto <= 0:
            row_result.errors.append("El monto resultante debe ser mayor a cero.")
            return row_result

        try:
            fecha_pago = self.fields['fecha_pago'].widget.clean(
                row.get('fecha_pago'))
        except Exception as e:
            row_result.errors.append(f"El formato de la fecha es inválido: {e}")
            return row_result

        tipo_pago_str = row.get('tipo_pago', '').upper().strip()
        if tipo_pago_str not in [Pagos.TipoPago.NORMAL, Pagos.TipoPago.IDENTIFICADO]:
            row_result.errors.append(
                f"El tipo de pago '{tipo_pago_str}' no es válido. Use NORMAL o IDENTIFICADO."
            )
            return row_result

        periodo_id = row.get('periodo')
        if not periodo_id:
            row_result.errors.append("El campo periodo es obligatorio.")
            return row_result
        try:
            periodo_obj = Periodo.objects.get(anio=periodo_id, fideicomiso=prestamo.cliente.fideicomiso)
        except Periodo.DoesNotExist:
            row_result.errors.append(
                f"No se encontró un periodo con id {periodo_id}.")
            return row_result

        try:
            with transaction.atomic():
                resultado = aplicar_pago_cuota(cuota_obj, monto)

                saldo_pendiente = (
                    cuota_obj.penalidad - cuota_obj.penalidad_pagado +
                    cuota_obj.interes_actual - cuota_obj.interes_pagado +
                    cuota_obj.capital_amortizado - cuota_obj.capital_pagado
                )
                if saldo_pendiente <= 0:
                    cuota_obj.estado = Cuota.Estado.PAGADA
                    cuota_obj.save(update_fields=["estado"])

                Pagos.objects.create(
                    prestamo=prestamo,
                    cuota=cuota_obj,
                    capital=resultado["capital_pagado"],
                    interes=resultado["interes_pagado"],
                    penalidad=resultado["mora_pagada"],
                    fecha=fecha_pago,
                    tipo_pago=tipo_pago_str,
                    periodo=periodo_obj,
                    creado_por=kwargs.get("user"),
                    modificado_por=kwargs.get("user"),
                )

                row_result.import_type = RowResult.IMPORT_TYPE_NEW

        except Exception as e:
            row_result.errors.append(f"Error al crear el pago: {e}")

        return row_result
