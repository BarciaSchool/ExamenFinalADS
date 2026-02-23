def aplicar_pago_cuota(cuota, monto):
    """
    Aplica `monto` a la cuota recibida en el orden:
    1. Mora (penalidad)   → cuota.penalidad_pagado
    2. Interés            → cuota.interes_pagado
    3. Capital            → cuota.capital_pagado

    Devuelve un dict con los valores efectivamente abonados y el saldo restante.
    """
    if monto <= 0:
        raise ValueError("El monto a pagar debe ser positivo")

    saldo_mora     = max(cuota.penalidad        - cuota.penalidad_pagado, 0)
    saldo_interes  = max(cuota.interes_actual   - cuota.interes_pagado,   0)
    saldo_capital  = max(cuota.capital_amortizado - cuota.capital_pagado, 0)

    pagado_mora    = min(monto, saldo_mora)
    monto         -= pagado_mora

    pagado_interes = min(monto, saldo_interes)
    monto         -= pagado_interes

    pagado_capital = min(monto, saldo_capital)
    monto         -= pagado_capital           

    cuota.penalidad_pagado     += pagado_mora
    cuota.interes_pagado       += pagado_interes
    cuota.capital_pagado       += pagado_capital
    cuota.save(update_fields=[
        "penalidad_pagado",
        "interes_pagado",
        "capital_pagado",
    ])

    return {
        "mora_pagada":     pagado_mora,
        "interes_pagado":  pagado_interes,
        "capital_pagado":  pagado_capital,
        "saldo_sin_usar":  monto,          
    }
