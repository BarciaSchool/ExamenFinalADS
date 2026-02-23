import { useNavigate } from "react-router-dom";
import { createTiposIdentificacion } from "@/api/clientes";
import TipoIdentificacionForm from "@/components/forms/TipoIdentificacionForm";
import { Button } from "flowbite-react";
import { ArrowLeft } from "lucide-react";
export default function CreateTipoIdentificacionPage() {
    const navigate = useNavigate();

    const handleSubmit = async (data) => {
        try {
            await createTiposIdentificacion(data);
            navigate("/identification");
        } catch (error) {
            console.error("Error al crear tipo", error);
            alert("Error al crear tipo de identificación");
        }
    };

    return (
        <div className="mx-auto mt-8 max-w-xl px-4">
            <Button
                color="gray"
                onClick={() => navigate("/identification")}
            >
                <ArrowLeft className="mr-2 h-5 w-5" />
                Volver
            </Button>
            <h1 className="mb-4 text-center text-2xl font-bold text-gray-800 dark:text-white">Crear Tipo de Identificación</h1>
            <TipoIdentificacionForm onSubmit={handleSubmit} />
        </div>
    );
}
