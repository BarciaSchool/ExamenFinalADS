import { useForm } from "react-hook-form";
import { Label, TextInput, Button, Card, Checkbox } from "flowbite-react";

function FormGroup({ id, label, error, children }) {
    return (
        <div className="space-y-1">
            <Label htmlFor={id}>{label}</Label>
            {children}
            {error && <p className="text-sm text-red-500">{error.message}</p>}
        </div>
    );
}

export default function TipoIdentificacionForm({ onSubmit, defaultValues = {} }) {
    const {
        register,
        handleSubmit,
        setValue,
        watch,
        formState: { errors },
    } = useForm({ defaultValues });

    return (
        <div className="mx-auto mt-8 max-w-2xl px-4">
            <Card>
                <form
                    onSubmit={handleSubmit(onSubmit)}
                    className="space-y-4"
                >
                    <FormGroup
                        id="nombre"
                        label="Nombre"
                        error={errors.nombre}
                    >
                        <TextInput
                            id="nombre"
                            placeholder="Ejemplo: Servicios Varios"
                            {...register("nombre", { required: "Campo requerido" })}
                            color={errors.nombre ? "failure" : undefined}
                        />
                    </FormGroup>

                    <FormGroup
                        id="activo"
                        label="Activo"
                        error={errors.activo}
                    >
                        <div className="flex items-center gap-2">
                            <Checkbox
                                id="activo"
                                checked={watch("activo")}
                                {...register("activo")}
                                onChange={(e) => setValue("activo", e.target.checked)}
                            />
                            <Label htmlFor="activo">Activo</Label>
                        </div>
                    </FormGroup>

                    <div className="flex justify-end">
                        <Button type="submit">Guardar</Button>
                    </div>
                </form>
            </Card>
        </div>
    );
}
