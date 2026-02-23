import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getActividadesEconomicasById, updateActividadesEconomicas } from "@/api/clientes";
import ActividadForm from "@/components/forms/ActividadForm";
import { Spinner } from "flowbite-react";

export default function ActividadEditPage() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [tipo, setTipo] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        getActividadesEconomicasById(id)
            .then((res) => setTipo(res.data))
            .catch((err) => {
                console.error("Error al cargar la actividad económica", err);
                alert("No se pudo cargar la actividad económica.");
                navigate("/actividad");
            })
            .finally(() => setLoading(false));
    }, [id, navigate]);

    const handleSubmit = async (data) => {
        try {
            await updateActividadesEconomicas(id, data);
            navigate("/actividad");
        } catch (error) {
            console.error("Error al actualizar actividad económica", error);
            alert("Error al actualizar actividad económica");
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
            <h1 className="mb-4 text-center text-2xl font-bold text-gray-800 dark:text-white">Editar Actividad Económica</h1>
            <ActividadForm
                onSubmit={handleSubmit}
                defaultValues={tipo}
            />
        </div>
    );
}
