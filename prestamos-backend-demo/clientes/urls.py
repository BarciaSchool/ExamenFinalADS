from rest_framework.routers import DefaultRouter
from django.urls import path, include
from clientes import views
from clientes.views import *

app_name = 'clients'  
router = DefaultRouter()
router.register(r'clientes', ClienteViewSet, basename='clientes')
router.register(r'tipo-identificacion', IdentificacionViewSet)
router.register(r'empresas', EmpresaViewSet)
router.register(r'actividades-economicas', ActividadEconomicaViewSet)
router.register(r'fideicomisos', FideicomisoViewSet)
urlpatterns = [
    path('api/', include(router.urls)),
    path('api/importar-clientes/', ImportClientesAPIView.as_view(),
         name='api-importar-clientes'),




]
