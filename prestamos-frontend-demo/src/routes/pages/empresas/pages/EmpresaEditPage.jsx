import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getEmpresaById, updateEmpresas } from "@/api/clientes";
import EmpresaForm from "@/components/forms/EmpresaForm";
import { Spinner } from "flowbite-react";

export default function EditEmpresaPage() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [empresa, setEmpresa] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        getEmpresaById(id)
            .then((res) => setEmpresa(res.data))
            .catch((err) => {
                console.error("Error al cargar empresa", err);
                alert("No se pudo cargar la empresa");
                navigate("/empresas");
            })
            .finally(() => setLoading(false));
    }, [id, navigate]);

    const handleSubmit = async (data) => {
        try {
            await updateEmpresas(id, data);
            navigate("/empresas");
        } catch (error) {
            console.error("Error al actualizar empresa", error);
            alert("Error al actualizar empresa");
        }
    };

    if (loading) {
        return (
            <div className="mt-20 flex justify-center">
                <Spinner size="xl" />
            </div>
        );
    }

    return (
        <div className="mx-auto mt-8 max-w-xl px-4">
            <h1 className="mb-4 text-center text-2xl font-bold text-gray-800 dark:text-white">Editar Empresa</h1>
            <EmpresaForm
                onSubmit={handleSubmit}
                defaultValues={empresa}
            />
        </div>
    );
}
