import { useEffect } from "react";
import { useForm } from "react-hook-form";
import { Button, TextInput, Card, Textarea } from "flowbite-react";
import FormGroup from "@/components/FormGroup";

export default function FideicomisoForm({
    onSubmit,
    defaultValues,           
    submitting = false,
    serverErrors = null,
}) {
    const {
        register,
        handleSubmit,
        formState: { errors },
        reset,
        setError,
    } = useForm({
        defaultValues: {
            razon_social: "",
            ruc: "",
            descripcion: "",
        },
    });

    useEffect(() => {
        if (defaultValues) {
            reset(defaultValues);
        }
    }, [defaultValues, reset]);

    useEffect(() => {
        if (!serverErrors) return;
        Object.entries(serverErrors).forEach(([field, messages]) => {
            const message = Array.isArray(messages) ? messages.join(" ") : String(messages);
            if (["razon_social", "ruc", "descripcion"].includes(field)) {
                setError(field, { type: "server", message });
            } else {
                setError("root.server", { type: "server", message });
            }
        });
    }, [serverErrors, setError]);

    return (
        <Card>
            <h1 className="mb-4 text-center text-2xl font-bold text-gray-800 dark:text-white">
                {defaultValues?.id ? "Editar Fideicomiso" : "Crear Fideicomiso"}
            </h1>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                <FormGroup id="razon_social" label="Razón Social" error={errors.razon_social}>
                    <TextInput
                        id="razon_social"
                        placeholder="Nombre del fideicomiso"
                        {...register("razon_social", { required: "Campo requerido" })}
                        disabled={submitting}
                    />
                </FormGroup>

                <FormGroup id="ruc" label="RUC" error={errors.ruc}>
                    <TextInput
                        id="ruc"
                        placeholder="1234567890001"
                        {...register("ruc")}
                        disabled={submitting}
                    />
                </FormGroup>

                <FormGroup id="descripcion" label="Descripción" error={errors.descripcion}>
                    <Textarea
                        id="descripcion"
                        placeholder="Descripción opcional"
                        {...register("descripcion")}
                        disabled={submitting}
                    />
                </FormGroup>

                {errors?.root?.server?.message && (
                    <p className="text-sm text-red-600">{errors.root.server.message}</p>
                )}

                <div className="flex justify-end">
                    <Button type="submit" disabled={submitting}>
                        {submitting ? "Guardando..." : "Guardar Fideicomiso"}
                    </Button>
                </div>
            </form>
        </Card>
    );
}
