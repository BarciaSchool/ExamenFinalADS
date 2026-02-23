from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Cargo, Departamento

admin.site.register(Cargo)
admin.site.register(Departamento)

class CustomUserAdmin(UserAdmin):
    list_display = ('cedula_identidad', 'first_name', 'last_name', 'email', 'is_staff', 'is_active','role')
    
    fieldsets = (
        (None, {'fields': ('cedula_identidad', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email', 'cargo', 'departamento')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions','role')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('cedula_identidad', 'password1', 'password2', 'first_name', 'last_name', 'email', 'cargo', 'departamento', 'is_active', 'is_staff', 'is_superuser'),
        }),
    )
    search_fields = ('cedula_identidad', 'first_name', 'last_name', 'email')
    ordering = ('cedula_identidad',)

admin.site.register(CustomUser, CustomUserAdmin)
