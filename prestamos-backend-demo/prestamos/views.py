from collections import defaultdict
import logging
from rest_framework.decorators import action
from django.db import transaction
from django.core.exceptions import ValidationError
from django.core.exceptions import ValidationError
from django.db import transaction
from rest_framework.response import Response
from rest_framework import status
from tablib import Dataset
import chardet
from django.utils.encoding import smart_str
from prestamos.models import Clientes, Prestamo
from prestamos.resources import PrestamoResource
from django.views.decorators.http import require_POST
from django.views.generic import ListView, CreateView, DetailView
from django.urls import reverse_lazy
from .models import Prestamo, Cuota
from .forms import PrestamoForm
from decimal import Decimal, ROUND_HALF_EVEN
from django.http import JsonResponse
import json
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render, redirect
from django.contrib import messages
from tablib import Dataset
from .resources import CuotaResource, PrestamoResource
import chardet
from rest_framework import viewsets
from .serializers import PrestamoSerializer, PrestamoSerializerCabecera
from django.utils.encoding import smart_str
from rest_framework.parsers import MultiPartParser
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from rest_framework import status
from datetime import datetime
from django_filters.rest_framework import DjangoFilterBackend
from django_filters import rest_framework as filters
from rest_framework import status
from django_filters import rest_framework as dj_filters
from gestion_prestamos.base import BaseModelViewSet
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework import status, serializers
import chardet
from tablib import Dataset
from django.utils.encoding import smart_str
from import_export.results import RowResult
from .resources import PrestamoResource

logger = logging.getLogger(__name__)


class PrestamoFilter(dj_filters.FilterSet):
    fideicomiso = dj_filters.NumberFilter(field_name="cliente__fideicomiso")

    fecha_min = dj_filters.DateFilter(field_name="fecha_inicio", lookup_expr="gte")
    fecha_max = dj_filters.DateFilter(field_name="fecha_inicio", lookup_expr="lte")

    class Meta:
        model = Prestamo
        fields = ["fideicomiso", "fecha_inicio"]



class PrestamoViewSet(BaseModelViewSet):
    queryset = Prestamo.objects.all()
    serializer_class = PrestamoSerializer
    filterset_class = PrestamoFilter

    search_fields = [
        "id_externo",
        "cliente__identificacion",
        "cliente__nombre",
        "cliente__apellido",
    ]
    ordering_fields = [
        "id",
        "fecha_inicio",
        "monto_inicial",
        "tasa_interes_anual",
        "cliente__nombre",
        "cliente__apellido",
    ]
    ordering = ["-id"]

    @action(detail=False, methods=["get"], url_path="sin-paginacion")
    def list_sin_paginacion(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class PrestamoViewSetCabecera(BaseModelViewSet):
    queryset = Prestamo.objects.all()
    serializer_class = PrestamoSerializerCabecera

    filterset_class = PrestamoFilter

    search_fields = [
        "id_externo",
        "cliente__identificacion",
        "cliente__nombre",
        "cliente__apellido",
    ]

    ordering_fields = [
        "id",
        "fecha_inicio",
        "monto_inicial",
        "tasa_interes_anual",
        "cliente__nombre",
        "cliente__apellido",
    ]
    ordering = ["-id"]

    model = Prestamo
    template_name = "prestamos/prestamo_detail.html"
    context_object_name = "prestamo"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cuotas_list = list(self.object.cuotas.all().order_by("numero_cuota"))
        cuota_a_pagar = None
        for cuota in cuotas_list:
            if cuota.estado in ("PENDIENTE", "PAGADA PARCIAL"):
                cuota_a_pagar = cuota
                break
        for cuota in cuotas_list:
            cuota.mostrar_boton = cuota == cuota_a_pagar
        context["cuotas"] = cuotas_list
        return context

    @action(detail=False, methods=["get"], url_path="sin-paginacion")
    def list_sin_paginacion(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


@csrf_exempt
@require_POST
def get_valor_a_la_fecha(request, prestamo_id, cuota_id):
    def parse_fecha(data):
        fecha_str = data.get("fecha")
        if not fecha_str:
            return None, "No se proporcionó la fecha."
        try:
            return datetime.strptime(fecha_str, "%Y-%m-%d").date(), None
        except ValueError:
            return None, 'Formato de fecha inválido. Use "YYYY-MM-DD".'

    def calcular_interes_generado(numero_dias, saldo, tasa_diaria):
        interes = saldo * tasa_diaria * Decimal(numero_dias)
        return interes.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)

    def calcular_dias(fecha_base, fecha_objetivo):
        return max((fecha_objetivo - fecha_base).days, 0)

    try:
        cuota = Cuota.objects.get(id=cuota_id, prestamo_id=prestamo_id)
        prestamo = cuota.prestamo
    except Cuota.DoesNotExist:
        return JsonResponse({"error": "Cuota no encontrada."}, status=404)
    except Prestamo.DoesNotExist:
        return JsonResponse({"error": "Préstamo no encontrado."}, status=404)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "JSON inválido."}, status=400)

    fecha_pago, error = parse_fecha(data)
    if error:
        return JsonResponse({"error": error}, status=400)

    tasa_diaria = (prestamo.tasa_interes_anual / Decimal("100.00")) / Decimal("360.00")

    fecha_inicio_interes = cuota.fecha_ultimo_pago or cuota.fecha_inicio

    if fecha_pago <= cuota.fecha_vencimiento:
        dias_interes = calcular_dias(fecha_inicio_interes, fecha_pago)
    else:
        dias_interes = calcular_dias(fecha_inicio_interes, cuota.fecha_vencimiento)

    print(dias_interes)

    dias_interes = min(dias_interes, 30)

    interes_devengado = calcular_interes_generado(
        dias_interes, cuota.saldo_inicial - cuota.capital_pagado, tasa_diaria
    )
    print(dias_interes, cuota.saldo_inicial, cuota.capital_pagado, interes_devengado)
    mora = Decimal("0.00")
    if fecha_pago > cuota.fecha_vencimiento:
        saldo_en_vencimiento = cuota.saldo_inicial - cuota.capital_pagado
        dias_mora = calcular_dias(cuota.fecha_vencimiento, fecha_pago)
        mora = calcular_interes_generado(dias_mora, saldo_en_vencimiento, tasa_diaria)
        print("Dias mora: %d" % dias_mora)

    interes_pagado_prev = cuota.interes_pagado or Decimal("0.00")
    capital_pagado_prev = cuota.capital_pagado or Decimal("0.00")
    penalidad_pagada_prev = cuota.penalidad_pagado or Decimal("0.00")

    capital_vencido = cuota.capital_amortizado

    total_bruto = (interes_devengado + mora + capital_vencido).quantize(
        Decimal("0.01"), ROUND_HALF_EVEN
    )

    total_interes_mora_pagado_prev = (
        interes_pagado_prev + penalidad_pagada_prev
    ).quantize(Decimal("0.01"), ROUND_HALF_EVEN)
    total_pagado_prev = capital_pagado_prev.quantize(Decimal("0.01"), ROUND_HALF_EVEN)

    total_pagar = (total_bruto - total_pagado_prev).quantize(
        Decimal("0.01"), ROUND_HALF_EVEN
    )
    if total_pagar < Decimal("0.00"):
        total_pagar = Decimal("0.00")

    saldo_pendiente_capital = cuota.saldo_pendiente

    deuda_total = (saldo_pendiente_capital + interes_devengado + mora).quantize(
        Decimal("0.01"), ROUND_HALF_EVEN
    )

    return JsonResponse(
        {"total": float(total_pagar), "deuda_total": float(deuda_total)}
    )


def calcular_interes_generado(numero_dias, saldo, tasa_diaria):
    """
    Calcula el interés generado por un préstamo.

    Parámetros:
      numero_dias (int): Número de días por los que se calcula el interés.
      saldo (Decimal): Saldo sobre el cual se calcula el interés.
      tasa_diaria (Decimal): Tasa diaria en forma decimal (por ejemplo, Decimal('0.001') para 0.1% diario).

    Retorna:
      Decimal: El interés generado, redondeado a dos decimales.
    """
    interes = saldo * tasa_diaria * Decimal(numero_dias)
    return interes.quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
