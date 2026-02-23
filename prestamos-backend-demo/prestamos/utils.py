from decimal import Decimal

def get_valor_a_la_fecha(cuota, fecha):
    """
    Función simplificada para demo.
    Calcula el valor de la cuota a una fecha específica.
    """
    return {
        "interes_devengado": Decimal("0.00"),
        "mora": Decimal("0.00"),
        "capital_vencido": cuota.capital_amortizado - (cuota.capital_pagado or Decimal("0.00")),
    }

def get_penalidad_generada_entre(cuota, fecha_inicio, fecha_fin):
    """
    Función simplificada para demo.
    Calcula la penalidad generada entre dos fechas.
    """
    return Decimal("0.00")
