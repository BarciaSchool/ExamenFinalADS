from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from rest_framework import viewsets
from rest_framework.views import APIView
from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Clientes, Identificacion, Fideicomiso, ActividadEconomica, Empresa
from .forms import ClientForm, FideicomisoForm, EmpresaForm, ActividadEconomicaForm
from django.shortcuts import render, redirect
from tablib import Dataset
from .resources import ClienteResource
import logging
from django.views import View
import chardet
from django.core.paginator import Paginator
from django.db.models import Q
from rest_framework.response import Response
from rest_framework import status
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import ProtectedError
from rest_framework.response import Response
from rest_framework import status
from .serializer import ClienteSerializer,ClienteLiteSerializer
from .serializer import (
    IdentificacionSerializer,
    EmpresaSerializer,
    ActividadEconomicaSerializer,
    FideicomisoSerializer,
)
from rest_framework.decorators import action
from rest_framework.response import Response
from gestion_prestamos.base import BaseModelViewSet
from django.db.models import Prefetch



class SafeDeleteMixin:
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except ProtectedError:
            return Response(
                {"detail": "No se puede eliminar porque está relacionado con otros registros."},
                status=status.HTTP_400_BAD_REQUEST
            )


class ClienteViewSet(SafeDeleteMixin, viewsets.ModelViewSet):
    queryset = Clientes.objects.all()
    serializer_class = ClienteSerializer

    filter_backends = [DjangoFilterBackend,
                       filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['fideicomiso']

    search_fields = ['identificacion', 'nombre',
                     'apellido', 'correo_electronico', 'numero_celular']

    ordering = ['-id'] 
    ordering_fields = ['id', 'identificacion', 'nombre',
                       'apellido', 'correo_electronico', 'numero_celular']

    @action(detail=False, methods=['get'], url_path='all', url_name='all')
    def all(self, request, *args, **kwargs):
        self.pagination_class = None
        queryset = self.filter_queryset(self.get_queryset())
        serializer = ClienteLiteSerializer(queryset, many=True)
        return Response(serializer.data)


class IdentificacionViewSet(SafeDeleteMixin, BaseModelViewSet):
    queryset = Identificacion.objects.all().order_by("id")
    serializer_class = IdentificacionSerializer
    search_fields = ["nombre"]
    ordering_fields = ["id", "nombre"]
    ordering = ["nombre"]


class EmpresaViewSet(SafeDeleteMixin, BaseModelViewSet):
    queryset = Empresa.objects.all().order_by("id")
    serializer_class = EmpresaSerializer
    search_fields = ["razon_social", "ruc"]
    ordering_fields = ["id", "razon_social", "ruc"]
    ordering = ["razon_social"]


class ActividadEconomicaViewSet(SafeDeleteMixin, BaseModelViewSet):
    queryset = ActividadEconomica.objects.all().order_by("nombre")
    serializer_class = ActividadEconomicaSerializer
    search_fields = ["nombre"]
    ordering_fields = ["id", "nombre", "activo"]
    ordering = ["-id"]


class FideicomisoViewSet(viewsets.ModelViewSet):
    serializer_class = FideicomisoSerializer
    queryset = Fideicomiso.objects.all()

    def get_queryset(self):
        return (
            self.queryset
            .prefetch_related(
                Prefetch(
                    "clientes",
                    queryset=Clientes.objects.filter(constituyente=True).only(
                        "id", "identificacion", "nombre", "apellido", "razon_social",
                        "correo_electronico", "numero_celular", "direccion",
                        "constituyente", "constituyente_adhente", "constituyente_beneficiario",
                        "fideicomiso_id"
                    ),
                    to_attr="constituyentes_prefetched",
                ),
                Prefetch(
                    "clientes",
                    queryset=Clientes.objects.filter(constituyente_adhente=True).only(
                        "id", "identificacion", "nombre", "apellido", "razon_social",
                        "correo_electronico", "numero_celular", "direccion",
                        "constituyente", "constituyente_adhente", "constituyente_beneficiario",
                        "fideicomiso_id"
                    ),
                    to_attr="adherentes_prefetched",
                ),
                Prefetch(
                    "clientes",
                    queryset=Clientes.objects.filter(constituyente_beneficiario=True).only(
                        "id", "identificacion", "nombre", "apellido", "razon_social",
                        "correo_electronico", "numero_celular", "direccion",
                        "constituyente", "constituyente_adhente", "constituyente_beneficiario",
                        "fideicomiso_id"
                    ),
                    to_attr="beneficiarios_prefetched",
                ),
            )
        )



def consultar_reportes_masivos(request):
    return render(request, "client/reportes_masivos.html")


class ImportClientesAPIView(APIView):
    """
    API para importar clientes desde un archivo CSV.
    """

    def post(self, request, *args, **kwargs):
        archivo = request.FILES.get('archivo')

        if not archivo:
            return Response({"error": "No se subió ningún archivo."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            file_data = archivo.read()
            detected = chardet.detect(file_data)
            encoding = detected['encoding'] or 'utf-8'
            dataset = Dataset().load(file_data.decode(encoding), format='csv')
        except Exception as e:
            return Response({"error": f"Error al leer el archivo: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

        resource = ClienteResource()
        result = resource.import_data(
            dataset, dry_run=True, raise_errors=False)

        errores = []
        for i, row_result in enumerate(result):
            if row_result.errors:
                errores.append(f"Fila {i + 1}: " + " | ".join(str(e)
                               for e in row_result.errors))

        if errores:
            return Response(
                {
                    "error": "Errores detectados en el archivo CSV.",
                    "detalles": errores
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        resource.import_data(dataset, dry_run=False)

        return Response({"success": "Importación realizada exitosamente."}, status=status.HTTP_201_CREATED)
