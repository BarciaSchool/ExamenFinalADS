from django.shortcuts import render
from django.db.models import Count
import json
from usuarios.views import CustomUser
from clientes.views import *
# Create your views here.

def dashboard_view(request):
    usuarios_por_departamento = CustomUser.objects.values('departamento__nombre').annotate(total=Count('id'))
    departamentos_labels = [f"{item['departamento__nombre']} ({item['total']})" for item in usuarios_por_departamento]
    departamentos_values = [item['total'] for item in usuarios_por_departamento]

    usuarios_por_cargo = CustomUser.objects.values('cargo__nombre').annotate(total=Count('id'))
    cargos_labels = [f"{item['cargo__nombre']} ({item['total']})" for item in usuarios_por_cargo]
    cargos_values = [item['total'] for item in usuarios_por_cargo]

    total_clientes = Clientes.objects.count()

    context = {
        'departamentos_labels_json': json.dumps(departamentos_labels),
        'departamentos_values_json': json.dumps(departamentos_values),
        'cargos_labels_json': json.dumps(cargos_labels),
        'cargos_values_json': json.dumps(cargos_values),
        'total_clientes': total_clientes,
    }

    return render(request, 'dashboard/dashboard.html', context)
