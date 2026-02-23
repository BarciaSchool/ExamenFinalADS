from import_export import resources, fields
from import_export.widgets import ForeignKeyWidget
from .models import Clientes, Fideicomiso, Identificacion
from import_export.results import RowResult

class ClienteResource(resources.ModelResource):
    fideicomiso = fields.Field(
        column_name='fideicomiso',
        attribute='fideicomiso',
        widget=ForeignKeyWidget(Fideicomiso, field='ruc')
    )
    tipo_identificacion = fields.Field(
        column_name='tipo_identificacion',
        attribute='tipo_identificacion',
        widget=ForeignKeyWidget(Identificacion, field='nombre')
    )
    constituyente = fields.Field(
        column_name='constituyente',
        attribute='constituyente'
    )
    constituyente_adhente = fields.Field(
        column_name='constituyente_adhente',
        attribute='constituyente_adhente'
    )
    constituyente_beneficiario = fields.Field(
        column_name='constituyente_beneficiario',
        attribute='constituyente_beneficiario'
    )

    class Meta:
        model = Clientes
        import_id_fields = ['identificacion']
        fields = (
            'identificacion',
            'fideicomiso',
            'nombre',
            'apellido',
            'razon_social',
            'correo_electronico',
            'numero_celular',
            'direccion',
            'tipo_identificacion',
            'constituyente',
            'constituyente_adhente',
            'constituyente_beneficiario',
        )

    def import_row(self, row, instance_loader, **kwargs):
        row_result = RowResult()

        campos_obligatorios = ['identificacion', 'fideicomiso', 'tipo_identificacion']
        for campo in campos_obligatorios:
            if not row.get(campo):
                row_result.errors.append(f"El campo '{campo}' es obligatorio.")

        if row.get("fideicomiso") and not Fideicomiso.objects.filter(ruc=row["fideicomiso"]).exists():
            row_result.errors.append(f"Fideicomiso con RUC '{row['fideicomiso']}' no existe.")

        if row.get("TIPO_IDENTIFICACION") and not Identificacion.objects.filter(nombre=row["TIPO_IDENTIFICACION"]).exists():
            row_result.errors.append(f"Tipo de identificación '{row['TIPO_IDENTIFICACION']}' no existe.")

        correo = row.get("correo_electronico")
        if correo and "@" not in correo:
            row_result.errors.append("El correo electrónico no tiene un formato válido.")

        celular = row.get("numero_celular")
        if celular and not celular.isdigit():
            row_result.errors.append("El número de celular debe contener solo dígitos.")

        if row_result.errors:
            return row_result

        return super().import_row(row, instance_loader, **kwargs)
