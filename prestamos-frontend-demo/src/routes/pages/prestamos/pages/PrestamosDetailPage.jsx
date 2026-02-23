import React, { useEffect, useState, useContext } from "react";
import { useParams } from "react-router-dom";
import { getPrestamoById } from "@/api/prestamos";
import { getClienteById } from "@/api/clientes";
import { Spinner, Card, Badge, Button } from "flowbite-react";
import ReusableTable from "@/components/Table";
import AmortizacionTable from "@/components/AmortizacionTable";
import PagoModal from "@/components/PagoModal";
import {
    DollarSign,
    CalendarDays,
    User,
    BadgePercent,
    ArrowDownUp,
    Contact2,
    BookUser,
} from "lucide-react";
import { AuthContext } from "@/contexts/AuthContext";
import { useToast } from "@/contexts/ToastContext";

export default function PrestamoDetailPage() {
    const { id } = useParams();
    const { user } = useContext(AuthContext);
    const isViewer = user?.role === "viewer" || 'contador';
    const showToast = useToast();

    const [prestamo, setPrestamo] = useState(null);
    const [isEspecial, setIsEspecial] = useState(false)
    const [cliente, setCliente] = useState(null);
    const [loading, setLoading] = useState(true);
    const [modalPago, setModalPago] = useState({ open: false, cuota: null });

    useEffect(() => {
        cargarPrestamo();
    }, []);

    const cargarPrestamo = async () => {
        setLoading(true);
        try {
            const res = await getPrestamoById(id);
            setPrestamo(res.data);

            if (res.data?.cliente) {
                const clienteRes = await getClienteById(res.data.cliente);
                setCliente(clienteRes.data);
            }
            const isEspecial = res.data.tipo_tabla_display === 'Especial'
            setIsEspecial(isEspecial)
        } catch (err) {
            console.error(err);
            alert("Error al cargar el préstamo o cliente");
        } finally {
            setLoading(false);
        }
    };

    if (loading) {
        return (
            <div className="mt-20 flex justify-center">
                <Spinner size="xl" />
            </div>
        );
    }

    const columns = [
        { key: "numero_cuota", label: "#" },
        { key: "fecha_vencimiento", label: "Vencimiento" },
        { key: "saldo_inicial", label: "Saldo Inicial" },
        { key: "cuota", label: "Cuota" },
        { key: "interes_actual", label: "Interés" },
        { key: "capital_amortizado", label: "Capital Amortizado" },
        { key: "penalidad", label: "Mora" },
        { key: "saldo_pendiente_estimado", label: "Saldo Est. Pendiente" },
        { key: "saldo_pendiente", label: "Saldo Real Pendiente" },
        {
            key: "estado",
            label: "Estado",
            render: (item) => (
                <Badge
                    color={
                        item.estado === "PAGADA"
                            ? "success"
                            : item.estado === "VENCIDA"
                                ? "failure"
                                : "warning"
                    }
                >
                    {item.estado}
                </Badge>
            ),
        },
        {
            key: "acciones",
            label: "Acciones",
            render: (cuota) =>
                cuota.mostrar_boton ? (
                    <Button
                        size="xs"
                        color="blue"
                        onClick={() => setModalPago({ open: true, cuota })}
                    >
                        Pagar
                    </Button>
                ) : null,
        },
    ];



    const getBadgeColor = (estado) => {
        switch (estado) {
            case "Pagado":
                return "success";
            case "Activo":
                return "warning";
            case "Moroso":
                return "failure";
            default:
                return "gray";
        }
    };

    return (
        <div className="mx-auto mt-8 space-y-8 px-4">
            <Card>
                <div className="flex items-center justify-between">
                    <h1 className="text-2xl font-bold text-gray-800 dark:text-white">
                        Detalle del Préstamo
                    </h1>
                </div>

                <div className="mt-6 grid grid-cols-1 gap-x-12 gap-y-4 text-gray-700 dark:text-gray-300 md:grid-cols-2">
                    {prestamo.id_externo && (
                        <p>
                            <strong>ID Externo:</strong> {prestamo.id_externo}
                        </p>
                    )}

                    {cliente && (
                        <>
                            <p className="flex items-center gap-2">
                                <User size={16} />
                                <strong>Cliente:</strong> {cliente.nombre} {cliente.apellido}
                            </p>
                            <p className="flex items-center gap-2">
                                <Contact2 size={16} />
                                <strong>Identificación:</strong> {cliente.identificacion}
                            </p>
                            <p>
                                <strong>Email:</strong> {cliente.correo_electronico}
                            </p>
                        </>
                    )}

                    {cliente?.fideicomiso ? (
                        <>
                            <p>
                                <strong>RUC Fideicomiso:</strong>{" "}
                                {cliente.fideicomiso.ruc || "No disponible"}
                            </p>
                            <p>
                                <strong>Fideicomiso:</strong>{" "}
                                {cliente.fideicomiso.razon_social || "No disponible"}
                            </p>
                        </>
                    ) : (
                        <>
                            <p>
                                <strong>RUC Fideicomiso:</strong> No disponible
                            </p>
                            <p>
                                <strong>Fideicomiso:</strong> No disponible
                            </p>
                        </>
                    )}

                    <p className="flex items-center gap-2">
                        <DollarSign size={16} />
                        <strong>Monto Inicial:</strong> ${prestamo.monto_inicial}
                    </p>
                    <p className="flex items-center gap-2">
                        <BadgePercent size={16} />
                        <strong>Tasa Interés Anual:</strong> {prestamo.tasa_interes_anual}%
                    </p>
                    <p>
                        <strong>Plazo:</strong> {prestamo.plazo_meses} meses
                    </p>
                    <p className="flex items-center gap-2">
                        <CalendarDays size={16} />
                        <strong>Fecha Inicio:</strong> {prestamo.fecha_inicio}
                    </p>
                    <p className="flex items-center gap-2">
                        <ArrowDownUp size={16} />
                        <strong>Saldo Pendiente:</strong> ${prestamo.saldo_capital}
                    </p>
                    <p className="flex items-center gap-2">
                        <ArrowDownUp size={16} />
                        <strong>Interés a la Fecha:</strong> ${prestamo.saldo_interes}
                    </p>
                    <p className="flex items-center gap-2">
                        <BookUser size={16} />
                        <strong>Tipo de Tabla:</strong> {prestamo.tipo_tabla_display || "No disponible"}
                    </p>
                    <p className="flex items-center gap-2">
                        <strong>Estado:</strong>
                        <Badge
                            color={getBadgeColor(prestamo.estado)}
                            className="!h-auto !w-auto !px-2 !py-0.5 !text-xs font-medium capitalize"
                        >
                            {prestamo.estado_display || prestamo.estado}
                        </Badge>
                    </p>
                </div>
            </Card>

            <h2 className="text-center text-2xl font-semibold text-gray-800 dark:text-white">
                Tabla de Amortización
            </h2>

            <div className="overflow-x-auto rounded-lg border border-gray-200 shadow-sm dark:border-gray-700">
                <ReusableTable columns={columns} data={prestamo.cuotas || []} />
            </div>

            <PagoModal
                open={modalPago.open}
                onClose={() => setModalPago({ open: false, cuota: null })}
                prestamoId={prestamo.id}
                cuotaId={modalPago.cuota?.id}
                onSuccess={cargarPrestamo}
            />
        </div>
    );
}
