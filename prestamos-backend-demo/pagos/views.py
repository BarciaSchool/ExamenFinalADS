from django.views.decorators.http import require_POST
from datetime import datetime
from decimal import Decimal
import traceback
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView
from django.contrib import messages
from .models import Pagos, Cuota, Prestamo
from .forms import PagosForm
from .services.pago_service import PagoService
from django.contrib.admin.views.decorators import staff_member_required
from .resources import PagoResource, PagoResourceNoValidate
from django.shortcuts import render
from tablib import Dataset
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.shortcuts import redirect
from django.contrib import messages
from .services.import_service import procesar_registro_pago, procesar_pago_masivo
import chardet
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from rest_framework import viewsets, mixins
from .serializers import PagoSerializer
from django_filters import rest_framework as filters
from django_filters.rest_framework import DjangoFilterBackend
from gestion_prestamos.base import BaseModelViewSet
from django.core.exceptions import ValidationError
from django.db import transaction


class PagoFilter(filters.FilterSet):
    fideicomiso = filters.NumberFilter(
        field_name="prestamo__cliente__fideicomiso")
    fecha_min = filters.DateFilter(field_name="fecha", lookup_expr="gte")
    fecha_max = filters.DateFilter(field_name="fecha", lookup_expr="lte")

    class Meta:
        model = Pagos
        fields = ["fideicomiso", "fecha_min", "fecha_max"]


class PagoViewSet(BaseModelViewSet):
    queryset = Pagos.objects.all().order_by("-fecha")
    serializer_class = PagoSerializer
    filterset_class = PagoFilter

    filterset_fields = ["prestamo__cliente__fideicomiso"]
    search_fields = ["prestamo__id_externo", "prestamo__cliente__nombre"]
    ordering_fields = ["fecha", "capital", "interes"]
    ordering = ["-fecha"]



class RegistrarPagoCuotaView(APIView):
    """
    API para registrar un pago de una cuota con validación de mes cerrado.
    """

    def post(self, request, prestamo_id, cuota_id):
        data = request.data.copy()

        fecha_pago_str = data.get("fecha")
        if not fecha_pago_str:
            return Response(
                {"error": "El campo 'fecha' es obligatorio."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            fecha_pago = datetime.strptime(fecha_pago_str, "%Y-%m-%d").date()
        except ValueError:
            return Response(
                {"error": f"La fecha '{fecha_pago_str}' no tiene formato válido (YYYY-MM-DD)."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            prestamo = Prestamo.objects.get(pk=prestamo_id)
        except Prestamo.DoesNotExist:
            return Response(
                {"error": f"El préstamo con id {prestamo_id} no existe."},
                status=status.HTTP_404_NOT_FOUND
            )

      

        if request.user and request.user.is_authenticated:
            data["creado_por"] = request.user.id
            data["modificado_por"] = request.user.id

        exito, mensaje = procesar_pago_masivo(prestamo_id, data, request.user)

        if exito:
            return Response({"message": mensaje}, status=status.HTTP_201_CREATED)
        else:
            return Response({"error": mensaje}, status=status.HTTP_400_BAD_REQUEST)


@csrf_exempt
@require_POST
def registrar_pago_cuota(request, prestamo_id, cuota_id):
    """
    Registrar un pago para una cuota específica delegando la lógica en el servicio.
    """
    exito, mensaje = procesar_pago_masivo(prestamo_id, request.POST)
    if exito:
        messages.success(request, mensaje)
        print(mensaje)
    else:
        messages.error(request, mensaje)
        print(mensaje)

    return redirect("prestamos:prestamo_detail", pk=prestamo_id)


def upload_csv(request):
    if request.method == 'POST':
        csv_file = request.FILES.get('archivo_csv')
        if not csv_file:
            messages.error(request, "No se ha subido ningún archivo.")
            return render(request, 'pagos/pagos_import.html')

        if not csv_file.name.endswith('.csv'):
            messages.error(request, "El archivo debe tener extensión .csv")
            return render(request, 'pagos/pagos_import.html')

        try:
            file_data = csv_file.read()
            detected = chardet.detect(file_data)
            encoding = detected['encoding'] or 'utf-8'
        except Exception as e:
            messages.error(request, "Error al leer el archivo: {}".format(e))
            return render(request, 'pagos/pagos_import.html')

        try:
            dataset = Dataset()
            data = dataset.load(file_data.decode(encoding), format='csv')
        except Exception as e:
            messages.error(request, "Error al cargar el CSV: {}".format(e))
            return render(request, 'pagos/pagos_import.html')

        resource = PagoResource()
        result = resource.import_data(data, dry_run=True)

        errores = []
        for row_result in result:
            if row_result.errors:
                errores.extend(row_result.errors)

        if errores:
            messages.error(
                request, "Se encontraron errores en el CSV: {}".format(errores))
            return render(request, 'pagos/pagos_import.html', {'result': result})
        else:
            resource.import_data(data, dry_run=False)
            messages.success(request, "Importación realizada exitosamente.")
            return render(request, 'pagos/pagos_import.html', {'result': result})

    return render(request, 'pagos/pagos_import.html')


class PagoImportAPIView(APIView):
    """
    API para importar pagos desde archivo CSV con validación de mes cerrado.
    """

    def post(self, request, *args, **kwargs):
        csv_file = request.FILES.get("archivo_csv")
        if not csv_file:
            return Response({"error": "No se ha subido ningún archivo."}, status=status.HTTP_400_BAD_REQUEST)

        if not csv_file.name.endswith(".csv"):
            return Response({"error": "El archivo debe tener extensión .csv."}, status=status.HTTP_400_BAD_REQUEST)

        # --- Lectura y decodificación ---
        try:
            file_data = csv_file.read()
            detected = chardet.detect(file_data)
            encoding = detected["encoding"] or "utf-8"
            decoded_data = file_data.decode(encoding)
        except Exception as e:
            return Response({"error": f"Error al leer el archivo: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        # --- Cargar dataset ---
        try:
            dataset = Dataset()
            dataset.load(decoded_data, format="csv")
        except Exception as e:
            return Response({"error": f"Error al cargar el CSV: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        errores = []
        for i, row in enumerate(dataset.dict):
            id_externo = row.get("id_externo")
            fecha_pago_str = row.get("fecha_pago")

            if not id_externo:
                errores.append(f"Fila {i+1}: Falta id_externo.")
                continue

            try:
                prestamo = Prestamo.objects.get(id_externo=id_externo)
            except Prestamo.DoesNotExist:
                errores.append(f"Fila {i+1}: No existe préstamo con id_externo {id_externo}.")
                continue

            # Validación de fecha
            if not fecha_pago_str:
                errores.append(f"Fila {i+1}: La fecha de pago es obligatoria.")
                continue

            try:
                fecha_pago = datetime.strptime(fecha_pago_str, "%d/%m/%Y").date()
            except ValueError:
                errores.append(f"Fila {i+1}: Fecha de pago '{fecha_pago_str}' no tiene formato válido (DD/MM/YYYY).")
                continue


        if errores:
            return Response(
                {"error": "Errores detectados en validación previa.", "detalles": errores},
                status=status.HTTP_400_BAD_REQUEST
            )

        resource = PagoResource()
        print("user en view:", request.user)
        result = resource.import_data(dataset, dry_run=True, user=request.user)

        errores_import = []
        for row_result in result:
            if row_result.errors:
                errores_import.extend([str(e) for e in row_result.errors])

        if errores_import:
            return Response(
                {"error": "Errores detectados en el archivo CSV.", "detalles": errores_import},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            with transaction.atomic():
                resource.import_data(dataset, dry_run=False, user=request.user)
        except Exception as e:
            print("Error en importación real:", e)
            print(traceback.format_exc())
            return Response(
                {"error": "Error inesperado durante la importación.", "detalles": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response({"success": "Importación realizada exitosamente."}, status=status.HTTP_200_OK)


class PagosImportNoValidateAPIView(APIView):
    """
    API para importar pagos desde archivo CSV sin validaciones de negocio,
    pero respetando cierre de mes.
    """

    def post(self, request, *args, **kwargs):
        csv_file = request.FILES.get("archivo_csv")
        if not csv_file:
            return Response({"error": "No se ha subido ningún archivo."}, status=status.HTTP_400_BAD_REQUEST)

        if not csv_file.name.endswith(".csv"):
            return Response({"error": "El archivo debe tener extensión .csv."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            file_data = csv_file.read()
            detected = chardet.detect(file_data)
            encoding = detected["encoding"] or "utf-8"
            decoded_data = file_data.decode(encoding)
        except Exception as e:
            return Response({"error": f"Error al leer el archivo: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            dataset = Dataset()
            dataset.load(decoded_data, format="csv")
        except Exception as e:
            return Response({"error": f"Error al cargar el CSV: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        errores = []
        for i, row in enumerate(dataset.dict):
            id_externo = row.get("id_externo")
            fecha_pago_str = row.get("fecha_pago")

            if not id_externo:
                errores.append(f"Fila {i+1}: Falta id_externo.")
                continue

            try:
                prestamo = Prestamo.objects.get(id_externo=id_externo)
            except Prestamo.DoesNotExist:
                errores.append(f"Fila {i+1}: No existe préstamo con id_externo {id_externo}.")
                continue

            if not fecha_pago_str:
                errores.append(f"Fila {i+1}: La fecha de pago es obligatoria.")
                continue

            try:
                fecha_pago = datetime.strptime(fecha_pago_str, "%d/%m/%Y").date()
            except ValueError:
                errores.append(f"Fila {i+1}: Fecha de pago '{fecha_pago_str}' no tiene formato válido (DD/MM/YYYY).")
                continue

          
        if errores:
            return Response(
                {"error": "Errores detectados en validación previa.", "detalles": errores},
                status=status.HTTP_400_BAD_REQUEST
            )

        resource = PagoResourceNoValidate()
        result = resource.import_data(dataset, dry_run=True, user=request.user)

        errores_import = []
        for row_result in result:
            if row_result.errors:
                errores_import.extend([str(e) for e in row_result.errors])

        if errores_import:
            return Response(
                {"error": "Errores detectados en el archivo CSV.", "detalles": errores_import},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            with transaction.atomic():
                resource.import_data(dataset, dry_run=False,user=request.user)
        except Exception as e:
            print("Error en importación real:", e)
            print(traceback.format_exc())
            return Response(
                {"error": "Error inesperado durante la importación.", "detalles": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response({"success": "Importación realizada exitosamente."}, status=status.HTTP_200_OK)