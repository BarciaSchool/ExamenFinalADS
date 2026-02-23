import { useNavigate } from "react-router-dom";
import { createEmpresas } from "@/api/clientes";
import EmpresaForm from "@/components/forms/EmpresaForm";
import { Button } from "flowbite-react";
import { ArrowLeft } from "lucide-react";

export default function CreateEmpresaPage() {
    const navigate = useNavigate();

    const handleSubmit = async (data) => {
        try {
            await createEmpresas(data);
            navigate("/empresas");
        } catch (error) {
            console.error("Error al crear empresa", error);
            alert("Error al crear empresa");
        }
    };

    return (
        <div className="mx-auto mt-8 max-w-xl px-4">
            <Button
                color="gray"
                onClick={() => navigate("/empresas")}
            >
                <ArrowLeft className="mr-2 h-5 w-5" />
                Volver
            </Button>
            <h1 className="mb-4 text-center text-2xl font-bold text-gray-800 dark:text-white">Crear Empresa</h1>
            <EmpresaForm onSubmit={handleSubmit} />
        </div>
    );
}
