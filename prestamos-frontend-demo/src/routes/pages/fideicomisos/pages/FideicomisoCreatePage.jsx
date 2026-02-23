import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { createFideicomisos } from "@/api/clientes";
import FideicomisoForm from "@/components/forms/FideicomisoForm";

export default function FideicomisoCreatePage() {
    const navigate = useNavigate();
    const [submitting, setSubmitting] = useState(false);
    const [serverErrors, setServerErrors] = useState(null);

    const handleSubmit = async (data) => {
        setSubmitting(true);
        setServerErrors(null);
        try {
            await createFideicomisos(data);
            navigate("/fideicomisos");
        } catch (err) {
            console.error("Error al crear fideicomiso", err);

            if (err?.response?.data && typeof err.response.data === "object") {
                setServerErrors(err.response.data);
            } else {
                alert("Ocurrió un error al guardar");
            }
        } finally {
            setSubmitting(false);
        }
    };

    return (
        <div className="mx-auto mt-8 max-w-2xl px-4">
            <FideicomisoForm onSubmit={handleSubmit} />

        </div>
    );
}
