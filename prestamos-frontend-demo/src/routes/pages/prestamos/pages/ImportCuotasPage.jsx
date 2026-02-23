import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Label, FileInput, Button, Alert, Card, Spinner } from "flowbite-react";
import { Upload, CheckCircle, XCircle,ArrowLeft } from "lucide-react";
import { importCuotas } from "@/api/cuentas";

export default function ImportarCuentasPage() {
    const navigate = useNavigate();
    const [file, setFile] = useState(null);
    const [message, setMessage] = useState(null);
    const [errors, setErrors] = useState([]);
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        setMessage(null);
        setErrors([]);
        setLoading(true);

        if (!file) {
            setMessage("Por favor selecciona un archivo CSV.");
            setLoading(false);
            return;
        }

        try {
            const formData = new FormData();
            formData.append("archivo", file);

            await importCuotas(formData);
            setMessage("Importación realizada con éxito.");
        } catch (err) {
            const res = err.response?.data;
            const errorMsg = res?.error || res?.detail || "Error al importar el archivo.";
            setMessage(errorMsg);

            const listaErrores = res?.detalles || res?.errors || [];
            if (listaErrores.length) {
                setErrors(listaErrores);

                const contenido = `Mensaje: ${errorMsg}\n\nDetalles:\n- ${listaErrores.join("\n- ")}`;
                const blob = new Blob([contenido], { type: "text/plain;charset=utf-8" });
                const url = URL.createObjectURL(blob);
                const a = document.createElement("a");
                a.href = url;
                a.download = "errores_importacion_cuotas.txt";
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                URL.revokeObjectURL(url);
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="mx-auto mt-10 max-w-2xl space-y-6 px-4">
            <Button color="gray" onClick={() => navigate("/prestamos")}>
                <ArrowLeft className="mr-2 h-5 w-5" />
                Volver
            </Button>
            <Card>
                <h2 className="text-xl font-bold text-gray-800 dark:text-white mb-4">
                    Importar Cuotas desde CSV
                </h2>

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <Label htmlFor="archivo" value="Archivo CSV de cuotas" />
                        <FileInput
                            id="archivo"
                            accept=".csv"
                            onChange={(e) => setFile(e.target.files[0])}
                        />
                    </div>

                    {loading ? (
                        <div className="flex justify-center">
                            <Spinner size="md" />
                        </div>
                    ) : (
                        <Button type="submit" className="w-full">
                            <Upload className="mr-2 h-5 w-5" />
                            Subir CSV
                        </Button>
                    )}
                </form>

                {message && (
                    <Alert
                        color={errors.length > 0 ? "failure" : "success"}
                        icon={errors.length > 0 ? XCircle : CheckCircle}
                        className="mt-4"
                    >
                        <p>{message}</p>
                        {errors.length > 0 && (
                            <ul className="list-disc list-inside mt-2 text-sm text-red-500 max-h-48 overflow-auto">
                                {errors.map((e, idx) => (
                                    <li key={idx}>{e}</li>
                                ))}
                            </ul>
                        )}
                    </Alert>
                )}
            </Card>
        </div>
    );
}
