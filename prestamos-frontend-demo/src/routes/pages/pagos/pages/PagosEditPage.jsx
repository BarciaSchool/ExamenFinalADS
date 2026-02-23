import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getPagoById, updatePago } from "@/api/pagos";
import { Button, Card, Label, TextInput, Spinner, Toast } from "flowbite-react";
import { ArrowLeft } from "lucide-react";

export default function PagoEditPage() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [pago, setPago] = useState(null);
    const [descripcion, setDescripcion] = useState("");
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [toast, setToast] = useState({ show: false, message: "", type: "success" });

    useEffect(() => {
        cargarPago();
    }, []);

    const cargarPago = async () => {
        try {
            const res = await getPagoById(id);
            setPago(res.data);
            setDescripcion(res.data.descripcion || "");
        } catch (err) {
            console.error("Error cargando pago", err);
            showToast("Error al cargar el pago.", "error");
        } finally {
            setLoading(false);
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setSaving(true);
        try {
            await updatePago(id, { descripcion });
            showToast("Descripción actualizada exitosamente.", "success");
            setTimeout(() => navigate("/pagos"), 1500); 
        } catch (err) {
            console.error("Error al actualizar descripción", err);
            showToast("Error al actualizar la descripción.", "error");
        } finally {
            setSaving(false);
        }
    };

    const showToast = (message, type = "success") => {
        setToast({ show: true, message, type });
        setTimeout(() => {
            setToast({ show: false, message: "", type: "success" });
        }, 3000); 
    };

    if (loading) {
        return (
            <div className="mt-20 flex justify-center">
                <Spinner size="xl" />
            </div>
        );
    }

    if (!pago) {
        return <div className="mt-20 flex justify-center text-gray-800 dark:text-white">Pago no encontrado</div>;
    }

    return (
        <div className="mx-auto mt-10 max-w-2xl space-y-6 px-4">
            {toast.show && (
                <div className="fixed right-5 top-5 z-50">
                    <Toast>
                        <div
                            className={`inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-lg ${toast.type === "success" ? "bg-green-100 text-green-500" : "bg-red-100 text-red-500"}`}
                        >
                            {toast.type === "success" ? (
                                <svg
                                    className="h-5 w-5"
                                    fill="currentColor"
                                    viewBox="0 0 20 20"
                                >
                                    <path
                                        fillRule="evenodd"
                                        d="M16.707 5.293a1 1 0 00-1.414 0L9 11.586 6.707 9.293a1 1 0 00-1.414 1.414l3 3a1 1 0 001.414 0l7-7a1 1 0 000-1.414z"
                                        clipRule="evenodd"
                                    />
                                </svg>
                            ) : (
                                <svg
                                    className="h-5 w-5"
                                    fill="currentColor"
                                    viewBox="0 0 20 20"
                                >
                                    <path
                                        fillRule="evenodd"
                                        d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-11V5a1 1 0 00-2 0v2a1 1 0 002 0zm-1 3a1 1 0 00-1 1v3a1 1 0 002 0v-3a1 1 0 00-1-1z"
                                        clipRule="evenodd"
                                    />
                                </svg>
                            )}
                        </div>
                        <div className="ml-3 text-sm font-normal">{toast.message}</div>
                    </Toast>
                </div>
            )}

            <Button
                color="gray"
                onClick={() => navigate("/pagos")}
            >
                <ArrowLeft className="mr-2 h-5 w-5" />
                Volver
            </Button>

            <Card>
                <h1 className="mb-4 text-2xl font-bold text-gray-800 dark:text-white">Editar Descripción del Pago #{pago.id}</h1>

                <form
                    onSubmit={handleSubmit}
                    className="space-y-4"
                >
                    <div>
                        <Label>Fecha de Pago</Label>
                        <p className="mt-1 rounded-md bg-gray-100 p-2 text-sm text-gray-700 dark:bg-gray-800 dark:text-gray-300">{pago.fecha}</p>
                    </div>

                    <div>
                        <Label>Capital Pagado</Label>
                        <p className="mt-1 rounded-md bg-gray-100 p-2 text-sm text-gray-700 dark:bg-gray-800 dark:text-gray-300">${pago.capital}</p>
                    </div>

                    <div>
                        <Label>Interés Pagado</Label>
                        <p className="mt-1 rounded-md bg-gray-100 p-2 text-sm text-gray-700 dark:bg-gray-800 dark:text-gray-300">${pago.interes}</p>
                    </div>

                    <div>
                        <Label>Penalidad Pagada</Label>
                        <p className="mt-1 rounded-md bg-gray-100 p-2 text-sm text-gray-700 dark:bg-gray-800 dark:text-gray-300">${pago.penalidad}</p>
                    </div>


                    <div>
                        <Label htmlFor="descripcion">Descripción</Label>
                        <TextInput
                            id="descripcion"
                            value={descripcion}
                            onChange={(e) => setDescripcion(e.target.value)}
                            placeholder="Ej: Pago final de cuota"
                            required
                        />
                    </div>
                    <div className="flex justify-end">
                        <Button
                            type="submit"
                            color="green"
                            disabled={saving}
                        >
                            {saving ? "Guardando..." : "Guardar Cambios"}
                        </Button>
                    </div>
                </form>
            </Card>
        </div>
    );
}
