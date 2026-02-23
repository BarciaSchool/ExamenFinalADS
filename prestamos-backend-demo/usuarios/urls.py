from django.urls import path
from usuarios import views

from rest_framework.routers import DefaultRouter
from .views import CargoViewSet, DepartamentoViewSet, UserViewSet

app_name = 'usuarios' 
router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')

router.register(r'cargos', CargoViewSet, basename='cargos')
router.register(r'departamentos', DepartamentoViewSet, basename='departamentos')

urlpatterns = router.urls
