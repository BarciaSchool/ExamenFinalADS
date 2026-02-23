import { useEffect, useState } from "react";
import { Modal, ModalBody, ModalHeader, ModalFooter, Button, Label, Select, TextInput, Textarea } from "flowbite-react";
import { Wallet, XCircle, CheckCircle } from "lucide-react";
import { getRecomendacionPago, registrarPago } from "@/api/prestamos";
import { useToast } from "@/contexts/ToastContext";
import { tipoPago } from "@/constants";

export default function PagoModal({ open, onClose, prestamoId, cuotaId, onSuccess }) {
    const [fechaPago, setFechaPago] = useState("");
    const [montoPago, setMontoPago] = useState("");
    const [descripcion, setDescripcion] = useState("");
    const [tipoPagoSeleccionado, setTipoPagoSeleccionado] = useState("");
    const [tiposPago, setTiposPago] = useState([]);
    const [recomendacion, setRecomendacion] = useState({ totalCuota: null, deudaTotal: null });
    const [loading, setLoading] = useState(false);
    const { showToast } = useToast();

    useEffect(() => {
        if (open) {
            setFechaPago(new Date().toISOString().split("T")[0]);
            setMontoPago("");
            setDescripcion("");
            setTipoPagoSeleccionado("");
            setRecomendacion({ totalCuota: null, deudaTotal: null });
            setTiposPago(tipoPago);
        }
    }, [open]);

    useEffect(() => {
        if (prestamoId && cuotaId && fechaPago) {
            cargarRecomendacionPago();
        }
    }, [fechaPago]);

    const cargarRecomendacionPago = async () => {
        try {
            const res = await getRecomendacionPago(prestamoId, cuotaId, fechaPago);
            setRecomendacion({
                totalCuota: res.data.total,
                deudaTotal: res.data.deuda_total,
            });
        } catch (err) {
            console.error("Error cargando recomendación de pago", err);
        }
    };

    const handleConfirmarPago = async () => {
        try {
            if (!prestamoId || !cuotaId || !fechaPago || !montoPago || !tipoPagoSeleccionado) {
                showToast("Todos los campos son requeridos", "failure");
                return;
            }

            setLoading(true);

            await registrarPago(prestamoId, cuotaId, {
                fecha: fechaPago,
                monto: montoPago,
                descripcion,
                tipo_pago: tipoPagoSeleccionado,
            });

            showToast("Pago registrado exitosamente", "success");
            onClose();
            if (onSuccess) onSuccess();

        } catch (err) {
            console.error("Error al registrar pago", err);

            let mensajeError = "Error al registrar el pago";

            if (err.response?.data) {
                if (typeof err.response.data === "object") {
                    mensajeError = Object.values(err.response.data).join(" • ");
                } else if (typeof err.response.data === "string") {
                    mensajeError = err.response.data;
                }
            }

            showToast(mensajeError, "failure");
        } finally {
            setLoading(false);
        }
    };

    return (
        <>
            <Modal show={open} size="lg" popup onClose={onClose}>
                <ModalHeader>
                    <div className="flex w-full items-center justify-center">
                        <Wallet className="mr-2 h-6 w-6 text-green-600" />
                        <span className="text-lg font-semibold text-gray-800 dark:text-white">
                            Registrar Pago
                        </span>
                    </div>
                </ModalHeader>

                <ModalBody>
                    <div className="space-y-4">
                        {/* Selección de Tipo de Pago */}
                        <div>
                            <Label htmlFor="tipoPago" value="">Tipo de Pago</Label>
                            <Select
                                id="tipoPago"
                                value={tipoPagoSeleccionado}
                                onChange={(e) => setTipoPagoSeleccionado(e.target.value)}
                                required
                            >
                                <option value="">Seleccione un tipo de pago...</option>
                                {tiposPago.map((t) => (
                                    <option key={t.value} value={t.value}>
                                        {t.label}
                                    </option>
                                ))}
                            </Select>
                        </div>

                        {/* Fecha de Pago */}
                        <div>
                            <Label htmlFor="fechaPago" value="">Fecha de Pago</Label>
                            <TextInput
                                id="fechaPago"
                                type="date"
                                value={fechaPago}
                                onChange={(e) => setFechaPago(e.target.value)}
                                required
                            />
                        </div>

                        {/* Monto a Pagar */}
                        <div>
                            <Label htmlFor="montoPago" value="">Monto a Pagar</Label>
                            <TextInput
                                id="montoPago"
                                type="number"
                                step="0.01"
                                value={montoPago}
                                onChange={(e) => setMontoPago(e.target.value)}
                                required
                            />
                        </div>

                        {/* Descripción */}
                        <div>
                            <Label htmlFor="descripcion" value="">Descripción (opcional)</Label>
                            <Textarea
                                id="descripcion"
                                rows={2}
                                value={descripcion}
                                onChange={(e) => setDescripcion(e.target.value)}
                                placeholder="Ej: Pago parcial cuota 5"
                            />
                        </div>

                        {/* Botones de sugerencia */}
                        {recomendacion.totalCuota && (
                            <div className="mt-4 flex flex-col items-center gap-2">
                                <Button color="blue" onClick={() => setMontoPago(recomendacion.totalCuota)}>
                                    Usar total cuota: ${recomendacion.totalCuota}
                                </Button>
                                <Button color="yellow" onClick={() => setMontoPago(recomendacion.deudaTotal)}>
                                    Usar deuda total: ${recomendacion.deudaTotal}
                                </Button>
                            </div>
                        )}
                    </div>
                </ModalBody>

                <ModalFooter className="flex justify-center gap-4">
                    <Button color="green" onClick={handleConfirmarPago} disabled={loading}>
                        Confirmar Pago
                    </Button>
                    <Button color="gray" onClick={onClose}>
                        <XCircle className="mr-2 h-5 w-5" />
                        Cancelar
                    </Button>
                </ModalFooter>
            </Modal>


        </>
    );
}
