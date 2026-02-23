import { useNavigate } from "react-router-dom";
import { createActividadesEconomicas } from "@/api/clientes";
import ActividadForm from "@/components/forms/ActividadForm"
import { Button } from "flowbite-react";
import { ArrowLeft } from "lucide-react";
export default function ActividadCreatePage() {
    const navigate = useNavigate();

    const handleSubmit = async (data) => {
        try {
            await createActividadesEconomicas(data);
            navigate("/actividad");
        } catch (error) {
            console.error("Error al crear actividad económica", error);
            alert("Error al crear actividad económica");
        }
    };

    return (
        <div className="mx-auto mt-8 max-w-xl px-4">
            <Button
                color="gray"
                onClick={() => navigate("/actividad")}
            >
                <ArrowLeft className="mr-2 h-5 w-5" />
                Volver
            </Button>
            <h1 className="mb-4 text-center text-2xl font-bold text-gray-800 dark:text-white">Crear Actividad Económica</h1>
            <ActividadForm onSubmit={handleSubmit} />
        </div>
    );
}
