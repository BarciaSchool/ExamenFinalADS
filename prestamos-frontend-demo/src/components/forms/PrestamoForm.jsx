import { useState, useEffect } from "react";
import { useForm, Controller } from "react-hook-form";
import { useNavigate } from "react-router-dom";
import { Card, Label, TextInput, Select, Button, ToggleSwitch, Toast } from "flowbite-react";
import FlowbiteReactSelect from "../FlowbiteSelect";
import useClienteOptions from "@/hooks/useClienteOptions";
import { estadosPrestamo, tipoTabla } from "@/constants";
import { useToast } from "@/contexts/ToastContext";
function FormGroup({ id, label, error, children }) {
    return (
        <div className="space-y-1">
            <Label htmlFor={id}>{label}</Label>
            {children}
            {error && <p className="text-sm text-red-500">{error.message}</p>}
        </div>
    );
}

export default function PrestamoForm({ defaultValues = {}, onSubmit }) {
    const navigate = useNavigate();
    const [submitting, setSubmitting] = useState(false);
    const { showToast } = useToast();

    const {
        register,
        handleSubmit,
        formState: { errors },
        control,
        setError,
    } = useForm({ defaultValues });

    const { options: clienteOptions, loading: loadingClientes } = useClienteOptions();

    const handleCustomSubmit = async (data) => {
        setSubmitting(true);
        try {
            await onSubmit(data);
            navigate("/prestamos");
        } catch (err) {
            const res = err?.response;
            if (res?.status === 400 && typeof res.data === "object") {
                if (res.data.detalle) {
                    showToast(res.data.detalle,"error");
                }
                Object.entries(res.data).forEach(([field, messages]) => {
                    const message = Array.isArray(messages)
                        ? messages.join(" ")
                        : String(messages);
                    setError(field, { type: "server", message });
                });
            } else {
                showToast("Ocurrió un error inesperado. Intenta otra vez.","error");
            }
        } finally {
            setSubmitting(false);
        }
    };

    return (
        <>


            <Card>
                <form onSubmit={handleSubmit(handleCustomSubmit)} className="space-y-4">
                    <FormGroup id="cliente" label="Cliente" error={errors.cliente}>
                        <Controller
                            name="cliente"
                            control={control}
                            rules={{ required: "Campo requerido" }}
                            render={({ field }) => (
                                <FlowbiteReactSelect
                                    options={clienteOptions}
                                    placeholder={loadingClientes ? "Cargando clientes..." : "Seleccione un cliente..."}
                                    value={field.value}
                                    onChange={field.onChange}
                                    error={errors.cliente?.message}
                                />
                            )}
                        />
                    </FormGroup>

                    <FormGroup id="tipo_tabla" label="Tipo de Tabla" error={errors.tipo_tabla}>
                        <Select id="tipo_tabla" {...register("tipo_tabla", { required: "Campo requerido" })}>
                            <option value="">Seleccione tipo de tabla</option>
                            {tipoTabla.map((e) => (
                                <option key={e.value} value={e.value}>
                                    {e.label}
                                </option>
                            ))}
                        </Select>
                    </FormGroup>

                    <FormGroup id="id_externo" label="ID Externo" error={errors.id_externo}>
                        <TextInput
                            id="id_externo"
                            placeholder="ID Externo del préstamo"
                            {...register("id_externo")}
                        />
                    </FormGroup>

                    <FormGroup id="monto_inicial" label="Monto Inicial" error={errors.monto_inicial}>
                        <TextInput
                            id="monto_inicial"
                            type="number"
                            step="0.01"
                            placeholder="Monto del préstamo"
                            {...register("monto_inicial", { required: "Campo requerido" })}
                        />
                    </FormGroup>

                    <FormGroup id="tasa_interes_anual" label="Tasa de Interés Anual (%)" error={errors.tasa_interes_anual}>
                        <TextInput
                            id="tasa_interes_anual"
                            type="number"
                            step="0.01"
                            placeholder="Ej: 10.00"
                            {...register("tasa_interes_anual", { required: "Campo requerido" })}
                        />
                    </FormGroup>

                    <FormGroup id="plazo_meses" label="Plazo (meses)" error={errors.plazo_meses}>
                        <TextInput
                            id="plazo_meses"
                            type="number"
                            placeholder="Ej: 12"
                            {...register("plazo_meses", { required: "Campo requerido" })}
                        />
                    </FormGroup>

                    <FormGroup id="fecha_inicio" label="Fecha de Inicio" error={errors.fecha_inicio}>
                        <TextInput
                            id="fecha_inicio"
                            type="date"
                            {...register("fecha_inicio", { required: "Campo requerido" })}
                        />
                    </FormGroup>

                    <FormGroup id="estado" label="Estado" error={errors.estado}>
                        <Select id="estado" {...register("estado", { required: "Campo requerido" })}>
                            <option value="">Seleccione estado</option>
                            {estadosPrestamo.map((e) => (
                                <option key={e.value} value={e.value}>
                                    {e.label}
                                </option>
                            ))}
                        </Select>
                    </FormGroup>

                    <div className="flex justify-end">
                        <Button type="submit" isProcessing={submitting}>
                            Guardar
                        </Button>
                    </div>
                </form>
            </Card>
        </>
    );
}
