from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission, User


class Cargo(models.Model):
    nombre = models.CharField(max_length=255)

    def __str__(self):
        return self.nombre


class Departamento(models.Model):
    nombre = models.CharField(max_length=255)

    def __str__(self):
        return self.nombre


ROLE_CHOICES = [
    ('viewer', 'Viewer'),
    ('admin', 'Admin'),
    ('contador', 'Contador'),
    ('negocios', 'Negocios'),
]


class CustomUser(AbstractUser):
    cedula_identidad = models.CharField(max_length=20, unique=True, blank=True, null=True)
    cargo = models.ForeignKey(Cargo, on_delete=models.PROTECT, null=True, blank=True)
    departamento = models.ForeignKey(Departamento, on_delete=models.PROTECT, null=True, blank=True)
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='viewer',
        help_text='Rol del usuario para control de accesos'
    )

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


