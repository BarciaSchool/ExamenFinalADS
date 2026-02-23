import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getFideicomisosById, updateFideicomisos } from "@/api/clientes";
import FideicomisoForm from "@/components/forms/FideicomisoForm";
import { Spinner } from "flowbite-react";

export default function FideicomisoEditPage() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [fideicomiso, setFideicomiso] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        getFideicomisosById(id)
            .then((res) => setFideicomiso(res.data)) 
            .catch((err) => {
                console.error("Error al cargar fideicomiso", err);
                alert("No se pudo cargar el fideicomiso");
                navigate("/fideicomisos");
            })
            .finally(() => setLoading(false));
    }, [id, navigate]);

    const handleSubmit = (data) => {
        updateFideicomisos(id, data)
            .then(() => navigate("/fideicomisos"))
            .catch((err) => {
                console.error("Error al actualizar fideicomiso", err);
                alert("Error al actualizar");
            });
    };

    if (loading) {
        return (
            <div className="mt-20 flex justify-center">
                <Spinner size="xl" />
            </div>
        );
    }

    if (!fideicomiso) return null;

    return (
        <div className="mx-auto mt-8 max-w-2xl px-4">
            <FideicomisoForm onSubmit={handleSubmit} defaultValues={fideicomiso} />
        </div>
    );
}
