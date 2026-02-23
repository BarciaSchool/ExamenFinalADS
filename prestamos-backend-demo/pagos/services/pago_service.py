from decimal import Decimal, ROUND_HALF_EVEN
from datetime import date
from prestamos.models import Cuota, Prestamo
from pagos.models import Pagos
import numpy_financial as npf


class PagoService:
    def __init__(self, prestamo: Prestamo, cuota: Cuota, monto_pago, tipo_pago, user, fecha_pago=None, descripcion=None):
        self.prestamo = prestamo
        self.cuota = cuota
        self.monto_pago = Decimal(monto_pago).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        self.fecha_pago = fecha_pago or date.today()
        self.descripcion = descripcion or ""
        self.tipo_pago = tipo_pago
        self.user = user

        self.tasa_diaria = (self.prestamo.tasa_interes_anual /
                            Decimal("100.00")) / Decimal("360.00")

        print(
            f"[INIT] PagoService creado para Préstamo#{prestamo.id}, Cuota#{cuota.id}")
        print(
            f"       monto_pago={self.monto_pago}, fecha_pago={self.fecha_pago}, descripción='{self.descripcion}'")
        print(f"       tasa_diaria={self.tasa_diaria}\n")

    def get_valor_a_la_fecha(self):
        """
        Calcula, para la cuota actual y la fecha de pago:
         - interes_devengado
         - mora
         - capital_vencido
         - total_due_sin_pagado
        """
        cuota = self.cuota
        fp = self.fecha_pago
        tasa_interes = self.tasa_diaria

        fecha_inicio_interes = cuota.fecha_ultimo_pago or cuota.fecha_inicio

        if fp <= cuota.fecha_vencimiento:
            dias_interes = max((fp - fecha_inicio_interes).days, 0)
        else:
            dias_interes = max(
                (cuota.fecha_vencimiento - fecha_inicio_interes).days, 0)

        dias_interes = min(dias_interes, 30)
        print(dias_interes)
        interes_devengado = (
            ((cuota.saldo_inicial - cuota.capital_pagado)
             * tasa_interes * Decimal(dias_interes))
            .quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        )

        mora = Decimal("0.00")
        if fp > cuota.fecha_vencimiento:
            saldo_en_vencimiento = cuota.saldo_inicial - cuota.capital_pagado
            dias_mora = (fp - cuota.fecha_vencimiento).days
            mora = (
                (saldo_en_vencimiento * tasa_interes * Decimal(dias_mora))
                .quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
            )

        capital_vencido = cuota.capital_amortizado

        interes_pagado_prev = cuota.interes_pagado or Decimal("0.00")
        capital_pagado_prev = cuota.capital_pagado or Decimal("0.00")
        penalidad_pagada_prev = cuota.penalidad_pagado or Decimal("0.00")

        total_bruto = interes_devengado + mora + capital_vencido

        total_pagado_prev = capital_pagado_prev
        total_due_sin_pagado = (
            total_bruto - total_pagado_prev).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
        if total_due_sin_pagado < Decimal("0.00"):
            total_due_sin_pagado = Decimal("0.00")

        return {
            "interes_devengado": interes_devengado,
            "mora": mora,
            "capital_vencido": capital_vencido,
            "total_due_sin_pagado": total_due_sin_pagado,
        }

    def registrar_pago(self):
        """
        Orquesta el proceso de asignar el pago recibido (self.monto_pago) a:
         1) Penalidad/mora
         2) Interés devengado
         3) Capital de la cuota actual
         4) Si sobra, abono extra a capital (regenerar tabla)
        """
        print(
            f"[registrar_pago] Iniciando pago para Cuota#{self.cuota.id} - Préstamo#{self.prestamo.id}")
        datos = self.get_valor_a_la_fecha()
        interes_dev = datos["interes_devengado"]
        mora = datos["mora"]
        capital_venc = datos["capital_vencido"]
        monto = self.monto_pago

        print(f"  > Monto inicial a aplicar: {monto}")
        print(
            f"  > Interés devengado: {interes_dev}, Mora: {mora}, Capital vencido: {capital_venc}\n")

        if monto <= Decimal("0.00"):
            print("  [registrar_pago] Monto <= 0, no se procesa.\n")
            return

        # ====== 1) Aplicar a mora/pago de penalidad primero ======
        penalidad_pagada = Decimal("0.00")
        if mora > Decimal("0.00"):
            print(f"  [Paso 1] Hay mora de {mora} por cubrir.")
            if monto >= mora:
                penalidad_pagada = mora
                monto -= mora
                self.cuota.penalidad_pagado += mora
                self.cuota.penalidad += mora
                print(
                    f"    - Se pagó toda la mora ({mora}). Monto restante = {monto}")
            else:
                penalidad_pagada = monto
                self.cuota.penalidad_pagado += monto
                self.cuota.penalidad += monto
                print(
                    f"    - Pago parcial de mora: {penalidad_pagada}. Cuota aún no cubre totalidad de mora.")
                monto = Decimal("0.00")
                self.cuota.fecha_ultimo_pago = self.fecha_pago
                self.cuota.save()
                self.crear_registro_pago(
                    capital=Decimal("0.00"),
                    interes=Decimal("0.00"),
                    penalidad=penalidad_pagada, )
                print("  [registrar_pago] Termina por pago parcial de penalidad.\n")
                return
        else:
            print(f"  [Paso 1] No hay mora a aplicar.\n")

        # ====== 2) Aplicar a interés devengado ======
        interes_pagado = Decimal("0.00")
        interes_pendiente_total = max(interes_dev, Decimal("0.00"))
        if monto > Decimal("0.00") and interes_pendiente_total > Decimal("0.00"):
            print(f"  [Paso 2] Interés pendiente: {interes_pendiente_total}")
            if monto >= interes_pendiente_total:
                interes_pagado = interes_pendiente_total
                monto -= interes_pendiente_total
                self.cuota.interes_pagado += interes_pagado
                print(
                    f"    - Se pagó todo el interés: {interes_pagado}. Monto restante = {monto}")
            else:
                interes_pagado = monto
                self.cuota.interes_pagado += monto
                print(f"    - Pago parcial de interés: {interes_pagado}.")
                monto = Decimal("0.00")
                self.cuota.fecha_ultimo_pago = self.fecha_pago
                self.cuota.save()
                self.crear_registro_pago(
                    capital=Decimal("0.00"),
                    interes=interes_pagado,
                    penalidad=penalidad_pagada,
                )
                print("  [registrar_pago] Termina por pago parcial de interés.\n")
                return
        else:
            print(
                f"  [Paso 2] No hay interés pendiente o monto insuficiente para cubrir interés.\n")

        # ====== 3) Aplicar a capital de la cuota actual ======
        capital_pagado = Decimal("0.00")
        capital_pendiente_cuota = max(
            capital_venc - (self.cuota.capital_pagado or Decimal("0.00")), Decimal("0.00"))
        if monto > Decimal("0.00") and capital_pendiente_cuota > Decimal("0.00"):
            print(
                f"  [Paso 3] Capital pendiente en la cuota: {capital_pendiente_cuota}")
            if monto >= capital_pendiente_cuota:
                capital_pagado = capital_pendiente_cuota
                monto -= capital_pendiente_cuota
                self.cuota.capital_pagado += capital_pagado
                self.cuota.estado = Cuota.Estado.PAGADA

                print(
                    f"    - Se pagó todo el capital de la cuota: {capital_pagado}. Monto restante = {monto}")
            else:
                capital_pagado = monto
                self.cuota.capital_pagado += monto
                monto = Decimal("0.00")
                estado_nuevo = Cuota.Estado.PAGADA if (
                    self.cuota.capital_pagado >= capital_venc) else Cuota.Estado.PENDIENTE
                self.cuota.estado = estado_nuevo
                print(
                    f"    - Pago parcial de capital: {capital_pagado}. Nuevo estado de cuota = {estado_nuevo}.")
                self.cuota.fecha_ultimo_pago = self.fecha_pago
                self.cuota.save()
                self.crear_registro_pago(
                    capital=capital_pagado,
                    interes=interes_pagado,
                    penalidad=penalidad_pagada,
                )
                print("  [registrar_pago] Termina por pago parcial de capital.\n")
                self.actualizar_estados()
                return
        else:
            print(
                f"  [Paso 3] No hay capital pendiente o monto insuficiente para cubrir capital.\n")

        # ====== 4) Si sobra monto, va como abono extra a capital ======
        abono_capital_extra = Decimal("0.00")
        if monto > Decimal("0.00"):
            abono_capital_extra = monto
            print(
                f"  [Paso 4] Hay abono extra a capital: {abono_capital_extra}")
            self.cuota.capital_pagado = (
                (self.cuota.capital_pagado + abono_capital_extra)
                .quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
            )
            capital_pagado += abono_capital_extra

            self.prestamo.regenerar = True

            if self.cuota.capital_pagado > self.cuota.capital_amortizado:
                self.cuota.capital_amortizado = self.cuota.capital_pagado

            self.cuota.save()
            print(
                f"    - Nuevo saldo pendiente del préstamo = {self.cuota.saldo_pendiente}")
            monto = Decimal("0.00")
        else:
            print(f"  [Paso 4] No hay abono extra a capital.\n")

        # ====== 5) Guardar cambios en cuota y préstamo antes de registrar el pago ======
        print(
            f"  [Paso 5] Guardando cuota y préstamo antes de crear el registro en Pagos...")
        self.cuota.fecha_ultimo_pago = self.fecha_pago
        print("Fecha pago: ", self.fecha_pago,
              "Fecha_ultimo_pago: ", self.cuota.fecha_ultimo_pago)

        if (self.cuota.estado == "PAGADA") and (self.cuota.interes_actual != self.cuota.interes_pagado):
            self.cuota.interes_actual = self.cuota.interes_pagado
        self.cuota.save()
        self.prestamo.save()
        print(
            f"    - Cuota fecha_ultimo_pago = {self.cuota.fecha_ultimo_pago}")
        print(
            f"    - Préstamo saldo_pendiente = {self.prestamo.saldo_pendiente}\n")

        # ====== 6) Crear el registro en la tabla Pagos ======
        print(
            f"  [Paso 6] Creando registro en Pagos: capital={capital_pagado}, interes={interes_pagado}, penalidad={penalidad_pagada}, abono_capital={abono_capital_extra}")
        self.crear_registro_pago(
            capital=capital_pagado,
            interes=interes_pagado,
            penalidad=penalidad_pagada,
        )
        print("    - Registro en Pagos creado.\n")

        # ====== 7) Si hubo abono extra, regenerar la tabla ======
        if self.prestamo.regenerar:
            print("  [Paso 7] Se requiere regenerar la tabla de amortización...")
            self.regenerar_tabla()
            self.prestamo.regenerar = False
            self.prestamo.save()
            print("    - Regeneración completada.\n")
        else:
            print("  [Paso 7] No se requiere regenerar la tabla.\n")

        # ====== 8) Actualizar estados finales del préstamo ======
        print("  [Paso 8] Actualizando estados finales del préstamo...")
        self.actualizar_estados()
        print("  [registrar_pago] Pago completo.\n")

    def crear_registro_pago(self, capital, interes, penalidad):
        """
        Inserta un registro en Pagos con el desglose completo.
        """
        try:
            pago = Pagos.objects.create(
                prestamo=self.prestamo,
                cuota=self.cuota,
                capital=capital.quantize(Decimal("0.01"), ROUND_HALF_EVEN),
                interes=interes.quantize(Decimal("0.01"), ROUND_HALF_EVEN),
                penalidad=penalidad.quantize(Decimal("0.01"), ROUND_HALF_EVEN),
                fecha=self.fecha_pago,
                descripcion=self.descripcion,
                tipo_pago=self.tipo_pago,
                creado_por=self.user if self.user else None,
                modificado_por=self.user if self.user else None,
            )
            print(f"    [crear_registro_pago] Pago registrado ID={pago.id}")
        except Exception as e:
            print(f"[ERROR] No se insertó el pago en Pagos: {e}")

    def actualizar_estados(self):
        """
        Ajusta el estado del préstamo y del próximo vencimiento.
        """
        print(
            f"[actualizar_estados] Iniciando actualización de estados para Préstamo#{self.prestamo.id}")
        if self.cuota.saldo_pendiente <= Decimal("0.00") and self.cuota.interes_pendiente <= Decimal("0.00"):
            print(
                f"  - La cuota#{self.cuota.id} no tiene saldo ni interés pendientes, se considera PAGADA.")
            cuotas_restantes = Cuota.objects.filter(
                anulada=False,
                prestamo=self.prestamo,
                estado__in=[Cuota.Estado.PENDIENTE]
            ).exclude(pk=self.cuota.pk).exists()
            if not cuotas_restantes:
                self.prestamo.estado = Prestamo.Estado.PAGADO
                self.prestamo.fecha_fin = self.fecha_pago
                print(f"  - No hay más cuotas pendientes. Préstamo marcado como PAGADO.")

        if self.prestamo.estado == Prestamo.Estado.PAGADO:
            Cuota.objects.filter(anulada=False, prestamo=self.prestamo).update(
                estado=Cuota.Estado.PAGADA)
            print(f"  - Todas las cuotas del préstamo se marcaron como PAGADA.")

        siguiente_cuota = Cuota.objects.filter(
            anulada=False,
            prestamo=self.prestamo,
            estado__in=[Cuota.Estado.PENDIENTE]
        ).order_by("numero_cuota").first()

        if siguiente_cuota:
            saldo = (
                siguiente_cuota.saldo_inicial
                + max((siguiente_cuota.interes_actual -
                      siguiente_cuota.interes_pagado), Decimal("0.00"))
                - siguiente_cuota.capital_pagado
            )
            self.prestamo.saldo_pendiente = saldo.quantize(
                Decimal("0.01"), ROUND_HALF_EVEN)
            print(
                f"  - Próxima cuota pendiente: #{siguiente_cuota.id}. Nuevo saldo pendiente del préstamo = {self.prestamo.saldo_pendiente}")
        else:
            self.prestamo.saldo_pendiente = Decimal("0.00")
            print(
                f"  - No hay más cuotas pendientes. Saldo pendiente del préstamo = 0.00")

        self.prestamo.save()
        print("[actualizar_estados] Actualización finalizada.\n")

    def regenerar_tabla(self):
        """
        Recalcula las cuotas futuras a partir del capital pendiente de esta cuota.
        Si el capital pendiente es cero, marca todas las cuotas restantes como pagadas y su valor en 0.
        """
        print(
            f"[regenerar_tabla] Iniciando regeneración para Préstamo#{self.prestamo.id}, Cuota#{self.cuota.id}")

        prestamo = self.prestamo
        cuota_actual = self.cuota

        monto_inicial = cuota_actual.saldo_pendiente
        numero_actual = cuota_actual.numero_cuota
        plazo_total = prestamo.plazo_meses
        meses_restantes = plazo_total - numero_actual

        print(f"  - Capital pendiente en cuota actual = {monto_inicial}")
        print(
            f"  - Cuota actual = {numero_actual}, Meses restantes = {meses_restantes}")

        cuotas_futuras = list(Cuota.objects.filter(
            anulada=False,
            prestamo=prestamo,
            numero_cuota__gt=numero_actual
        ).order_by("numero_cuota"))

        if meses_restantes <= 0:
            print("  - No quedan meses por regenerar.")
            return

        if monto_inicial <= Decimal("0.00"):
            print(
                "  - El capital pendiente es 0 → marcar todas las cuotas futuras en 0 y PAGADAS.")
            for cu in cuotas_futuras:
                cu.saldo_inicial = Decimal("0.00")
                cu.cuota = Decimal("0.00")
                cu.interes_actual = Decimal("0.00")
                cu.capital_amortizado = Decimal("0.00")
                cu.estado = Cuota.Estado.PAGADA
                print(
                    f"    * Cuota futura #{cu.id} marcada como PAGADA (valores a 0).")
            if cuotas_futuras:
                Cuota.objects.bulk_update(
                    cuotas_futuras,
                    ['saldo_inicial', 'cuota', 'interes_actual',
                        'capital_amortizado', 'estado']
                )
            prestamo.saldo_pendiente = Decimal("0.00")
            prestamo.save()
            print(f"  - Préstamo saldo_pendiente actualizado a 0.00.")
            print("[regenerar_tabla] Regeneración completada con cuotas pagadas.\n")
            return

        tasa_mensual = (prestamo.tasa_interes_anual /
                        Decimal("100.00")) / Decimal("12.00")
        print(f"  - Tasa mensual = {tasa_mensual}")

        cuota_fija = Decimal(
            str(abs(npf.pmt(float(tasa_mensual), meses_restantes, float(monto_inicial))))
        ).quantize(Decimal("0.01"), ROUND_HALF_EVEN)
        print(f"  - Nueva cuota fija calculada = {cuota_fija}")

        saldo_pend = monto_inicial
        cuotas_para_bulk = []

        for i, cu in enumerate(cuotas_futuras, start=1):
            interes_periodo = (
                saldo_pend * tasa_mensual).quantize(Decimal("0.01"), ROUND_HALF_EVEN)
            capital_amortizado = (
                cuota_fija - interes_periodo).quantize(Decimal("0.01"), ROUND_HALF_EVEN)

            if i == meses_restantes:
                capital_amortizado = saldo_pend.quantize(
                    Decimal("0.01"), ROUND_HALF_EVEN)
                cuota_fija = (
                    capital_amortizado + interes_periodo).quantize(Decimal("0.01"), ROUND_HALF_EVEN)
                print(
                    f"    * Última cuota futura (#{cu.id}): capital_amortizado ajustado = {capital_amortizado}, cuota_fija ajustada = {cuota_fija}")

            cu.saldo_inicial = saldo_pend.quantize(
                Decimal("0.01"), ROUND_HALF_EVEN)
            cu.cuota = cuota_fija
            cu.interes_actual = interes_periodo
            cu.capital_amortizado = capital_amortizado
            cu.estado = Cuota.Estado.PENDIENTE

            print(
                f"    * Cuota futura #{cu.id} -> saldo_inicial={cu.saldo_inicial}, cuota={cu.cuota}, interes_actual={cu.interes_actual}, capital_amortizado={cu.capital_amortizado}")

            cuotas_para_bulk.append(cu)
            saldo_pend = (
                saldo_pend - capital_amortizado).quantize(Decimal("0.01"), ROUND_HALF_EVEN)

        if cuotas_para_bulk:
            Cuota.objects.bulk_update(
                cuotas_para_bulk,
                ['saldo_inicial', 'cuota', 'interes_actual',
                    'capital_amortizado', 'estado']
            )
            print("  - bulk_update aplicado a cuotas futuras.")

        primera_futura = cuotas_futuras[0] if cuotas_futuras else None
        if primera_futura:
            nuevo_saldo = (
                primera_futura.saldo_inicial
                + max((primera_futura.interes_actual -
                      primera_futura.interes_pagado), Decimal("0.00"))
                - primera_futura.capital_pagado
            )
            prestamo.saldo_pendiente = nuevo_saldo.quantize(
                Decimal("0.01"), ROUND_HALF_EVEN)
            print(
                f"  - Nuevo saldo pendiente del préstamo (post-regenerar) = {prestamo.saldo_pendiente}")
        else:
            prestamo.saldo_pendiente = Decimal("0.00")
            print(
                "  - No hay cuotas futuras; saldo pendiente del préstamo se pone en 0.00")

        prestamo.save()
        print("[regenerar_tabla] Regeneración completada.\n")
