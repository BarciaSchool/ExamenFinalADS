from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import CustomUser, Cargo, Departamento
from .forms import CustomUserForm, CustomUserEditForm, CargoForm, DepartamentoForm, CustomLoginForm, \
    CustomPasswordChangeForm
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView, PasswordResetView, \
    PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
from django.db.models import ProtectedError
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework import viewsets, permissions
from .models import Cargo, Departamento
from .serializers import CargoSerializer, DepartamentoSerializer, CustomUserSerializer, CustomUserCreateSerializer


class CargoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Cargo.objects.all()
    serializer_class = CargoSerializer


class DepartamentoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Departamento.objects.all()
    serializer_class = DepartamentoSerializer


def error404(request, exception):
    return render(request, '404.html', status=404)


class UserViewSet(viewsets.ModelViewSet):
    queryset = CustomUser.objects.all()
    permission_classes = [permissions.IsAdminUser]

    def get_serializer_class(self):
        if self.action == 'create':
            return CustomUserCreateSerializer
        return CustomUserSerializer

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {'detail': 'No se puede eliminar este usuario porque está relacionado con otros registros.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception:
            return Response(
                {'detail': 'Error inesperado al eliminar usuario.'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


@login_required
def perfil_usuario(request):
    return render(request, "users/perfil.html")


class CambiarContrasenaView(LoginRequiredMixin, PasswordChangeView):
    form_class = CustomPasswordChangeForm
    template_name = 'users/configuracion.html'
    success_url = reverse_lazy('usuarios:perfil')


class CustomPasswordResetView(PasswordResetView):
    template_name = 'login/reset.html'
    success_url = reverse_lazy('reseteo_done')


class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'login/reset_done.html'


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'login/reset_confirm.html'
    success_url = reverse_lazy('reseteo_completo')


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'login/reset_complete.html'
