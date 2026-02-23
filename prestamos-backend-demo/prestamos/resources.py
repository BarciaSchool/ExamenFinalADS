from .models import Cuota, Prestamo
from datetime import datetime
from import_export import resources, fields
from .models import Prestamo, Clientes
from decimal import Decimal, InvalidOperation
from import_export.results import RowResult
from import_export.widgets import DateWidget, ForeignKeyWidget, DecimalWidget, IntegerWidget, CharWidget, BooleanWidget
from import_export.fields import Field
import logging
import datetime


date_formats = ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%d/%m/%y', '%d-%m-%y']
logger = logging.getLogger(__name__)


class FlexibleDateWidget:
    """
    Widget que limpia múltiples formatos de fecha y renderiza en YYYY-MM-DD.
    Soporta strings en varios formatos, objetos date/datetime y números (Excel).
    """

    def __init__(self, formats=None):
        self.formats = formats or [
            "%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%Y/%m/%d"
        ]

    def clean(self, value, row=None, *args, **kwargs):
        if not value:
            return None

        if isinstance(value, datetime.date):
            return value
        if isinstance(value, datetime.datetime):
            return value.date()

        if isinstance(value, (int, float)):
            try:
                return datetime.date(1899, 12, 30) + datetime.timedelta(days=int(value))
            except Exception:
                raise ValueError(f"No se pudo convertir el número '{value}' a fecha.")

        value = str(value).strip()
        for fmt in self.formats:
            try:
                return datetime.datetime.strptime(value, fmt).date()
            except (ValueError, TypeError):
                continue

        raise ValueError(f"No se pudo parsear la fecha: {value}")

    def render(self, value, obj=None):
        if not value:
            return ''
        return value.strftime('%Y-%m-%d')


class PrestamoResource(resources.ModelResource):
    cliente = fields.Field(
        column_name='CLIENTE_ID',
        attribute='cliente',
        widget=ForeignKeyWidget(Clientes, field='identificacion')
    )
    id_externo = fields.Field(column_name='ID_EXTERNO', attribute='id_externo')
    monto_inicial = fields.Field(column_name='MONTO_INICIAL', attribute='monto_inicial')
    tasa_interes_anual = fields.Field(column_name='TASA_INTERES_ANUAL', attribute='tasa_interes_anual')
    plazo_meses = fields.Field(column_name='PLAZO_MESES', attribute='plazo_meses')
    fecha_inicio = fields.Field(column_name='FECHA_INICIO', attribute='fecha_inicio', widget=FlexibleDateWidget())
    estado = fields.Field(column_name='ESTADO', attribute='estado')
    saldo_pendiente = fields.Field(column_name='SALDO_PENDIENTE', attribute='saldo_pendiente')
    fecha_fin = fields.Field(column_name='FECHA_FIN', attribute='fecha_fin',widget=FlexibleDateWidget())
    interes_mora = fields.Field(column_name='INTERES_MORA', attribute='interes_mora')
    penalidad = fields.Field(column_name='PENALIDAD', attribute='penalidad')
    regenerar = fields.Field(column_name='REGENERAR', attribute='regenerar')
    tipo_tabla = fields.Field(column_name='TIPO_TABLA', attribute='tipo_tabla')

    class Meta:
        model = Prestamo
        import_id_fields = ['id_externo']
        fields = (
            'cliente', 'id_externo', 'monto_inicial', 'tasa_interes_anual',
            'plazo_meses', 'fecha_inicio', 'estado', 'saldo_pendiente',
            'fecha_fin', 'interes_mora', 'penalidad', 'regenerar',
            'tipo_tabla'
        )

    def import_row(self, row, instance_loader, **kwargs):
        row_result = RowResult()

        try:
            row['ESTADO'] = row['ESTADO'].upper()
        except Exception:
            row_result.errors.append("Falta o error al convertir el campo ESTADO.")

        if row.get('ESTADO') not in [c[0] for c in Prestamo.Estado.choices]:
            row_result.errors.append(f"Estado inválido: {row.get('ESTADO')}")

        if not Clientes.objects.filter(identificacion=row.get("CLIENTE_ID")).exists():
            row_result.errors.append(f"Cliente {row.get('CLIENTE_ID')} no existe.")

        for campo, tipo in [
            ('MONTO_INICIAL', Decimal), ('TASA_INTERES_ANUAL', Decimal),
            ('SALDO_PENDIENTE', Decimal), ('INTERES_MORA', Decimal),
            ('PENALIDAD', Decimal), ('PLAZO_MESES', int)
        ]:
            try:
                if row.get(campo):
                    row[campo] = tipo(row[campo])
            except (InvalidOperation, ValueError, TypeError):
                row_result.errors.append(f"Error de conversión en {campo}.")

        if row_result.errors:
            row_result.import_type = RowResult.IMPORT_TYPE_ERROR
            return row_result

        return super().import_row(row, instance_loader, **kwargs)

class CuotaResource(resources.ModelResource):
    prestamo = fields.Field(
        column_name='prestamo_id_externo',
        attribute='prestamo',
        widget=ForeignKeyWidget(Prestamo, 'id_externo')
    )
    numero_cuota = fields.Field(
        column_name='numero_cuota',
        attribute='numero_cuota',
        widget=IntegerWidget()
    )
    fecha_inicio = fields.Field(
        column_name='fecha_inicio',
        attribute='fecha_inicio',
        widget=FlexibleDateWidget()
    )
    fecha_vencimiento = fields.Field(
        column_name='fecha_vencimiento',
        attribute='fecha_vencimiento',
        widget=FlexibleDateWidget()
    )
    saldo_inicial = fields.Field(
        column_name='saldo_inicial',
        attribute='saldo_inicial',
        widget=DecimalWidget()
    )
    cuota = fields.Field(
        column_name='cuota',
        attribute='cuota',
        widget=DecimalWidget()
    )
    interes_actual = fields.Field(
        column_name='interes_actual',
        attribute='interes_actual',
        widget=DecimalWidget()
    )
    capital_amortizado = fields.Field(
        column_name='capital_amortizado',
        attribute='capital_amortizado',
        widget=DecimalWidget()
    )
    capital_pagado = fields.Field(
        column_name='capital_pagado',
        attribute='capital_pagado',
        widget=DecimalWidget()
    )
    interes_pagado = fields.Field(
        column_name='interes_pagado',
        attribute='interes_pagado',
        widget=DecimalWidget()
    )
    penalidad = fields.Field(
        column_name='penalidad',
        attribute='penalidad',
        widget=DecimalWidget()
    )
    penalidad_pagado = fields.Field(
        column_name='penalidad_pagado',
        attribute='penalidad_pagado',
        widget=DecimalWidget()
    )
    fecha_ultimo_pago = fields.Field(
        column_name='fecha_ultimo_pago',
        attribute='fecha_ultimo_pago',
        widget=FlexibleDateWidget()
    )
    estado = fields.Field(
        column_name='estado',
        attribute='estado'
    )
    provision_generada = fields.Field(
        column_name='provision_generada',
        attribute='provision_generada',
        widget=IntegerWidget()
    )

    def get_instance(self, instance_loader, row):
        try:
            return super().get_instance(instance_loader, row)
        except Exception as e:
            print("Error en fila:", row)
            raise e

    class Meta:
        model = Cuota
        import_id_fields = ('prestamo', 'numero_cuota')
        fields = (
            'prestamo', 'numero_cuota', 'fecha_inicio', 'fecha_vencimiento',
            'saldo_inicial', 'cuota', 'interes_actual', 'capital_amortizado',
            'capital_pagado', 'interes_pagado', 'penalidad', 'penalidad_pagado',
            'fecha_ultimo_pago', 'estado', 'provision_generada'
        )
        skip_unchanged = True
        report_skipped = True
        use_transactions = True
