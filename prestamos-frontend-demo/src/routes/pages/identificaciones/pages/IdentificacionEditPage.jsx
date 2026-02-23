import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getTiposIdentificacionById, updateTiposIdentificacion } from "@/api/clientes";
import TipoIdentificacionForm from "@/components/forms/TipoIdentificacionForm";
import { Spinner } from "flowbite-react";

export default function EditTipoIdentificacionPage() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [tipo, setTipo] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        getTiposIdentificacionById(id)
            .then((res) => setTipo(res.data))
            .catch((err) => {
                console.error("Error al cargar el tipo de identificación", err);
                alert("No se pudo cargar el tipo de identificación.");
                navigate("/client/identification");
            })
            .finally(() => setLoading(false));
    }, [id, navigate]);

    const handleSubmit = async (data) => {
        try {
            await updateTiposIdentificacion(id, data);
            navigate("/identification");
        } catch (error) {
            console.error("Error al actualizar tipo", error);
            alert("Error al actualizar tipo de identificación");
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
            <h1 className="mb-4 text-center text-2xl font-bold text-gray-800 dark:text-white">Editar Tipo de Identificación</h1>
            <TipoIdentificacionForm
                onSubmit={handleSubmit}
                defaultValues={tipo}
            />
        </div>
    );
}
