import { useState, useEffect } from "react";
import { useFideicomiso } from "@/contexts/FideicomisoContext";
import { useNavigate } from "react-router-dom";
import { Card, Button, Select, Label } from "flowbite-react";

export default function SeleccionarFideicomisoPage() {
    const { fideicomisos, selectedFideicomiso, setSelectedFideicomiso } = useFideicomiso();
    const [temp, setTemp] = useState(selectedFideicomiso ?? "");
    const navigate = useNavigate();

    useEffect(() => {
        if (selectedFideicomiso && fideicomisos.length > 0) {
            navigate("/", { replace: true });
        }
    }, [selectedFideicomiso, fideicomisos, navigate]);

    const handleConfirm = () => {
        if (temp) {
            setSelectedFideicomiso(Number(temp));
        }
    };

    return (
        <div className="flex min-h-screen items-center justify-center bg-gray-100 dark:bg-gray-900">
            <Card className="w-full max-w-md">
                <h1 className="text-xl font-semibold text-gray-800 dark:text-white">Seleccionar Fideicomiso</h1>
                <p className="text-sm text-gray-600 dark:text-gray-300">Debe elegir un fideicomiso para continuar.</p>

                <div className="space-y-2">
                    <Label htmlFor="fideicomiso">Fideicomiso</Label>
                    <Select
                        id="fideicomiso"
                        value={temp}
                        onChange={(e) => setTemp(e.target.value)}
                        required
                    >
                        <option value="">-- Seleccionar --</option>
                        {fideicomisos.map((f) => (
                            <option key={f.id} value={f.id}>
                                {f.razon_social}
                            </option>
                        ))}
                    </Select>

                    <Button
                        onClick={handleConfirm}
                        disabled={!temp}
                        className="w-full"
                        color="blue"
                    >
                        Confirmar y continuar
                    </Button>
                </div>
            </Card>
        </div>
    );
}
