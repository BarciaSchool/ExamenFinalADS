import { useForm } from "react-hook-form";
import { Label, TextInput, Button, Card } from "flowbite-react";

function FormGroup({ id, label, error, children }) {
    return (
        <div className="space-y-1">
            <Label htmlFor={id}>{label}</Label>
            {children}
            {error && <p className="text-sm text-red-500">{error.message}</p>}
        </div>
    );
}

export default function EmpresaForm({ onSubmit, defaultValues = {} }) {
    const {
        register,
        handleSubmit,
        formState: { errors },
    } = useForm({ defaultValues });

    return (
        <Card>
            <form
                onSubmit={handleSubmit(onSubmit)}
                className="space-y-4"
            >
                <FormGroup
                    id="ruc"
                    label="RUC"
                    error={errors.ruc}
                >
                    <TextInput
                        id="ruc"
                        placeholder="Ingrese RUC"
                        {...register("ruc", { required: "Campo requerido" })}
                        color={errors.ruc ? "failure" : undefined}
                    />
                </FormGroup>

                <FormGroup
                    id="razon_social"
                    label="Razón Social"
                    error={errors.razon_social}
                >
                    <TextInput
                        id="razon_social"
                        placeholder="Ingrese Razón Social"
                        {...register("razon_social", { required: "Campo requerido" })}
                        color={errors.razon_social ? "failure" : undefined}
                    />
                </FormGroup>

                <FormGroup
                    id="correo"
                    label="Correo"
                    error={errors.correo}
                >
                    <TextInput
                        id="correo"
                        placeholder="Ingrese Correo"
                        type="email"
                        {...register("correo")}
                        color={errors.correo ? "failure" : undefined}
                    />
                </FormGroup>

                <div className="flex justify-end">
                    <Button type="submit">Guardar</Button>
                </div>
            </form>
        </Card>
    );
}
