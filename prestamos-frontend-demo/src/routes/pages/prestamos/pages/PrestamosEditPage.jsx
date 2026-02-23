import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getPrestamoById, updatePrestamo } from "@/api/prestamos";
import PrestamoForm from "@/components/forms/PrestamoForm";
import { Spinner } from "flowbite-react";
import { useToast } from "@/contexts/ToastContext"; 

export default function EditPrestamoPage() {
    const { id } = useParams();
    const navigate = useNavigate();
    const { showToast } = useToast();

    const [prestamo, setPrestamo] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        getPrestamoById(id)
            .then((res) => setPrestamo(res.data))
            .catch((err) => {
                console.error("Error al cargar préstamo", err);
                showToast("No se pudo cargar el préstamo", "error");
                navigate("/prestamos");
            })
            .finally(() => setLoading(false));
    }, [id, navigate, showToast]);

    const handleSubmit = async (data) => {
        try {
            await updatePrestamo(id, data);
            showToast("Préstamo actualizado correctamente", "success");
            navigate("/prestamos");
        } catch (error) {
            console.error("Error al actualizar préstamo", error);

            if (error.response?.data?.non_field_errors?.length) {
                showToast(error.response.data.non_field_errors[0], "error");
            } else {
                showToast("Error al actualizar el préstamo", "error");
            }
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
            <h1 className="mb-4 text-center text-2xl font-bold text-gray-800 dark:text-white">
                Editar Préstamo
            </h1>
            <PrestamoForm onSubmit={handleSubmit} defaultValues={prestamo} />
        </div>
    );
}
