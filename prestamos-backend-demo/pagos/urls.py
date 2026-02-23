from django.urls import path, include
from .views import registrar_pago_cuota, upload_csv, RegistrarPagoCuotaView, PagoViewSet, PagoImportAPIView, PagosImportNoValidateAPIView
from rest_framework.routers import DefaultRouter

app_name = 'pagos'  
router = DefaultRouter()
router.register(r'pagos', PagoViewSet, basename='pagos')
urlpatterns = [
    path('api/', include(router.urls)),
    path('api/import/', PagoImportAPIView.as_view(), name='pago-import'),
    path('api/import/no-validate/', PagosImportNoValidateAPIView.as_view(),
         name='pago-import-no-validate'),
    path('<int:prestamo_id>/cuotas/<int:cuota_id>/registrar_pago/',
         registrar_pago_cuota, name='registrar_pago_cuota'),
    path('importar-pagos/', upload_csv, name='importar_pagos'),
    path('<int:prestamo_id>/<int:cuota_id>/registrar_pago/',
         RegistrarPagoCuotaView.as_view(), name='registrar_pago_cuota')
]
