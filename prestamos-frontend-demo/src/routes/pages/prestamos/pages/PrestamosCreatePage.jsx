import { useNavigate } from "react-router-dom";
import PrestamoForm from "@/components/forms/PrestamoForm";
import { createPrestamo } from "@/api/prestamos";

export default function CreatePrestamoPage() {
    const navigate = useNavigate();

    const handleSubmit = async (data) => {
        try {
            await createPrestamo(data);
            navigate("/prestamos");
        } catch (error) {
            console.error("Error al crear préstamo", error);
            throw error; 
        }
    };

    return (
        <div className="mx-auto mt-8 max-w-xl px-4">
            <h1 className="mb-4 text-center text-2xl font-bold text-gray-800 dark:text-white">
                Crear Préstamo
            </h1>
            <PrestamoForm onSubmit={handleSubmit} />
        </div>
    );
}
