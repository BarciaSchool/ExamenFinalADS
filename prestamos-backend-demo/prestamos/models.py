from django.db import models
from clientes.models import Clientes
from .utils import get_valor_a_la_fecha, get_penalidad_generada_entre
from decimal import Decimal, ROUND_HALF_EVEN
from datetime import date


def calcular_valor_cuota(cuota, fecha_pago):
    """
    Dada una cuota y una fecha de pago, devuelve un dict con:
     - interes_devengado
     - mora
     - capital_vencido
     - total_due_sin_pagado
    """
    tasa_interes = (cuota.prestamo.tasa_interes_anual /
                    Decimal("100.00")) / Decimal("360.00")
    # 1) Fecha de inicio de cálculo de interés corriente
    fecha_inicio_interes = cuota.fecha_ultimo_pago or cuota.fecha_inicio

    # 2) Días sin mora (hasta vencimiento si se pasó)
    if cuota.estado == "PAGADA":
        dias_interes = 0
    elif fecha_pago <= cuota.fecha_vencimiento:
        dias_interes = max((fecha_pago - fecha_inicio_interes).days, 0)
    else:
        dias_interes = max(
            (cuota.fecha_vencimiento - fecha_inicio_interes).days, 0)

    # 3) Interés devengado
    interes_devengado = (
        (cuota.saldo_inicial * tasa_interes * Decimal(dias_interes))
        .quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    )

    # 4) Mora si paga después de vencimiento
    mora = Decimal("0.00")
    if fecha_pago > cuota.fecha_vencimiento:
        saldo_real_en_venc = cuota.get_saldo_pendiente_a_fecha(
            cuota.fecha_vencimiento)
        dias_mora = (fecha_pago - cuota.fecha_vencimiento).days
        mora = (
            (saldo_real_en_venc * tasa_interes * Decimal(dias_mora))
            .quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        )

    # 5) Capital originalmente amortizado
    capital_vencido = cuota.capital_amortizado - cuota.capital_pagado

    # 6) Pagos previos en esta cuota
    total_pagado_prev = (
        (cuota.interes_pagado or Decimal("0.00")) +
        (cuota.capital_pagado or Decimal("0.00")) +
        (cuota.penalidad_pagado or Decimal("0.00"))
    )

    # 7) Total bruto debido
    total_bruto = interes_devengado + mora + capital_vencido

    # 8) Total sin pagar
    total_due_sin_pagado = (total_bruto - total_pagado_prev) \
        .quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    if total_due_sin_pagado < 0:
        total_due_sin_pagado = Decimal("0.00")

    return {
        "interes_devengado": interes_devengado,
        "mora": mora,
        "capital_vencido": capital_vencido,
        "total_due_sin_pagado": total_due_sin_pagado,
    }


class Prestamo(models.Model):
    class Estado(models.TextChoices):
        ACTIVO = 'ACT', 'Activo'
        PAGADO = 'PAG', 'Pagado'

    class TipoTabla(models.TextChoices):
        ALEMANA = 'A', 'Alemana'
        FRANCESA = 'F', 'Francesa'
        ESPECIAL = 'E', 'Especial'

    cliente = models.ForeignKey(
        Clientes, on_delete=models.PROTECT, related_name="prestamos"
    )
    id_externo = models.CharField(
        max_length=20, blank=True, null=True, default=None, unique=True
    )
    monto_inicial = models.DecimalField(max_digits=15, decimal_places=2)
    tasa_interes_anual = models.DecimalField(max_digits=5, decimal_places=2)
    plazo_meses = models.PositiveIntegerField()
    fecha_inicio = models.DateField()
    estado = models.CharField(
        max_length=3, choices=Estado.choices, default=Estado.ACTIVO
    )
    tipo_tabla = models.CharField(
        max_length=3, choices=TipoTabla.choices, default=TipoTabla.FRANCESA
    )
    saldo_pendiente = models.DecimalField(
        max_digits=15, decimal_places=2, default=0.00
    )
    fecha_fin = models.DateField(blank=True, null=True)
    interes_mora = models.DecimalField(
        max_digits=5, decimal_places=2, default=0.00
    )
    penalidad = models.DecimalField(
        max_digits=12, decimal_places=2, default=0.00
    )
    regenerar = models.BooleanField(default=0)

    def get_saldo_capital_pendiente_a_fecha(self, fecha=date.today()):
        from pagos.models import Pagos
        capital_total = sum(
            c.capital_amortizado for c in self.cuotas.filter(anulada=False))

        pagos = Pagos.objects.filter(prestamo=self, fecha__lte=fecha)
        print(
            f"[DEBUG] Pagos hasta {fecha}: {[(p.fecha, p.capital) for p in pagos]}")

        capital_pagado = sum(p.capital for p in pagos)
        print(
            f"[DEBUG] Capital total esperado: {capital_total}, Capital pagado: {capital_pagado}")

        return max(capital_total - capital_pagado, Decimal("0.00"))

    def get_interes_pendiente_a_fecha(self, fecha=date.today()):
        """
        Calcula el interés pendiente del préstamo a una fecha específica.
        Se suma el interés de las cuotas vencidas hasta la fecha y se restan los pagos aplicados.
        """
        cuotas = self.cuotas.filter(anulada=False)

        interes_total = sum(c.interes_actual for c in cuotas)
        interes_pagado = sum(
            p.interes
            for cuota in cuotas
            for p in cuota.pagos.filter(fecha__lte=fecha)
        )

        return max(interes_total - interes_pagado, Decimal("0.00"))

    def get_mora_pendiente_a_fecha(self, fecha_inicio, fecha_final):
        """
        Calcula la mora total acumulada hasta la fecha, usando get_penalidad_generada_entre.
        Solo aplica a cuotas con saldo base > 0 en el rango.
        """

        mora_total = Decimal("0.00")

        for cuota in self.cuotas.filter(anulada=False):
            if cuota.get_saldo_capital() > 0 or cuota.get_interes_pendiente() > 0:
                penalidad = get_penalidad_generada_entre(
                    cuota, fecha_inicio, fecha_final)
                mora_total += penalidad

        return mora_total.quantize(Decimal("0.01"))

    def get_estado_deuda_prestamo(self, fecha_fin):
        i_total = Decimal("0.00")
        m_total = Decimal("0.00")
        c_total = Decimal("0.00")

        for cuota in self.cuotas.filter(anulada=False, fecha_vencimiento__lte=fecha_fin, prestamo=self):
            valores = get_valor_a_la_fecha(cuota, fecha_fin)

            i = valores["interes_devengado"]
            m = valores["mora"]
            c = valores["capital_vencido"]

            i_total += i
            m_total += m
            c_total += c

        return i_total, m_total, c_total

    def get_valores_acumulados_a_fecha(self, fecha_pago: date = None) -> dict[str, Decimal]:
        """
        Recorre todas las cuotas del préstamo y acumula:
         - interes_devengado
         - mora
         - capital_vencido
         - total_due_sin_pagado
        a la fecha indicada (hoy por defecto), devolviendo siempre Decimals.
        """
        if fecha_pago is None:
            fecha_pago = date.today()

        totales: dict[str, Decimal] = {
            "interes_devengado": Decimal("0.00"),
            "mora": Decimal("0.00"),
            "capital_vencido": Decimal("0.00"),
            "total_due_sin_pagado": Decimal("0.00"),
        }

        for cuota in self.cuotas.filter(anulada=False):
            valores = calcular_valor_cuota(cuota, fecha_pago)
            for clave, valor in valores.items():
                totales[clave] += valor

        for clave, valor in totales.items():
            totales[clave] = valor.quantize(
                Decimal("0.01"), rounding=ROUND_HALF_EVEN)

        return totales

    def __str__(self):
        return f"Préstamo #{self.id_externo} - {self.get_estado_display()}"


class Cuota(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        PAGADA = "PAGADA", "Pagada"
        VENCIDA = "VENCIDA", "Vencida"

    prestamo = models.ForeignKey(
        Prestamo, on_delete=models.CASCADE, related_name="cuotas")
    id_externo = models.CharField(
        max_length=20, blank=True, null=True, default=None)
    numero_cuota = models.PositiveIntegerField()
    fecha_inicio = models.DateField()
    fecha_vencimiento = models.DateField()
    saldo_inicial = models.DecimalField(max_digits=10, decimal_places=2)
    cuota = models.DecimalField(
        max_digits=10, decimal_places=2)
    interes_actual = models.DecimalField(max_digits=10, decimal_places=2)
    capital_amortizado = models.DecimalField(max_digits=10, decimal_places=2)

    capital_pagado = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00"))
    interes_pagado = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00"))
    penalidad = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00"))
    penalidad_pagado = models.DecimalField(
        max_digits=10, decimal_places=2, default=Decimal("0.00"))
    fecha_ultimo_pago = models.DateField(null=True, blank=True)
    estado = models.CharField(
        max_length=10, choices=Estado.choices, default=Estado.PENDIENTE)
    provision_generada = models.BooleanField(default=0)
    anulada = models.BooleanField(default=False)

    @property
    def saldo_pendiente(self):
        """
        Calcula el saldo pendiente como la diferencia entre el saldo inicial y el capital pagado.
        """
        return self.saldo_inicial - self.capital_pagado

    @property
    def saldo_pendiente_cuota(self):
        """
        Calcula el saldo pendiente como la diferencia entre el saldo inicial y el capital pagado.
        """
        return self.saldo_inicial - self.capital_pagado

    @property
    def saldo_pendiente_estimado(self):
        """
        Calcula el saldo pendiente como la diferencia entre el saldo inicial y el capital pagado.
        """
        return self.saldo_inicial - self.capital_amortizado

    @property
    def penalidad_pendiente(self):
        return self.penalidad - self.penalidad_pagado

    @property
    def interes_acumulado(self):
        """
        Suma el interés actual más la penalidad.
        """
        return self.interes_actual

    @property
    def interes_pendiente(self):
        """
        Resta el interés pagado del interés acumulado.
        """
        return self.interes_acumulado - self.interes_pagado

    @property
    def deuda_total(self):
        """
        Calcula la deuda total como la suma del saldo pendiente y el interés pendiente.
        """
        return self.saldo_pendiente + self.interes_pendiente

    def get_saldo_pendiente_a_fecha(self, fecha):
        pagos = self.pagos.filter(fecha__lte=fecha)
        capital_pagado = sum(p.capital for p in pagos)
        interes_pagado = sum(p.interes for p in pagos)

        capital_restante = max(self.capital_amortizado -
                               capital_pagado, Decimal("0.00"))
        interes_restante = max(self.interes_actual -
                               interes_pagado, Decimal("0.00"))

        return capital_restante + interes_restante

    def get_saldo_capital(self):
        """
        Devuelve el capital pendiente de la cuota.
        """
        if hasattr(self, 'pagos'):
            capital_pagado = self.pagos.aggregate(total=models.Sum('capital'))[
                'total'] or Decimal("0.00")
        else:
            capital_pagado = Decimal("0.00")
        return max(Decimal(self.capital_amortizado) - capital_pagado, Decimal("0.00"))

    def get_interes_pendiente(self):
        """
        Devuelve el interés pendiente de la cuota.
        """
        if hasattr(self, 'pagos'):
            interes_pagado = self.pagos.aggregate(total=models.Sum('interes'))[
                'total'] or Decimal("0.00")
        else:
            interes_pagado = Decimal("0.00")
        return max(Decimal(self.interes_actual) - interes_pagado, Decimal("0.00"))

    def update_capital_amortizado(self):
        if self.capital_amortizado < self.capital_pagado:
            self.capital_amortizado = self.capital_pagado
            self.save()

    def __str__(self):
        return f"Cuota {self.numero_cuota} - Prestamo: {self.prestamo}"
