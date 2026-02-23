from django.urls import path, include
from .views import get_valor_a_la_fecha
from rest_framework.routers import DefaultRouter
from .views import PrestamoViewSet, PrestamoViewSetCabecera

app_name = "prestamos"

router = DefaultRouter()
router.register(r'prestamos', PrestamoViewSet, basename='prestamos')
router.register(r'prestamos-cab', PrestamoViewSetCabecera,
                basename='prestamos-cab')

urlpatterns = [
    path('api/', include(router.urls)),

    path('api/valor/<int:prestamo_id>/<int:cuota_id>/',
         get_valor_a_la_fecha, name='get_valor_a_la_fecha'),

]
