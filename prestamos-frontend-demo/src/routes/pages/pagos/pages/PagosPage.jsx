import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import dayjs from "dayjs";
import {
    TextInput,
    Button,
    Tooltip,
    Pagination,
    Toast,
    Badge,
    Spinner
} from "flowbite-react";
import { X, Pencil, Upload } from "lucide-react";
import { getPagos } from "@/api/pagos";
import ReusableTable from "@/components/Table";
import FiltroRangoFechas from "@/components/FiltroRangoFechas";
import { div } from "framer-motion/client";

export default function PagosPage() {
    const navigate = useNavigate();

    const [pagos, setPagos] = useState([]);
    const [total, setTotal] = useState(0);
    const itemsPerPage = 10;
    const [currentPage, setCurrentPage] = useState(1);
    const totalPages = Math.ceil(total / itemsPerPage);

    const [fechaInicio, setFechaInicio] = useState(dayjs().subtract(120, "day").format("YYYY-MM-DD"));
    const [fechaFin, setFechaFin] = useState(dayjs().format("YYYY-MM-DD"));

    const [search, setSearch] = useState("");
    const [debouncedSearch, setDebouncedSearch] = useState("");

    const [loading, setLoading] = useState(false);
    const [toast, setToast] = useState({ show: false, message: "", type: "success" });

    useEffect(() => {
        const timeout = setTimeout(() => setDebouncedSearch(search), 300);
        return () => clearTimeout(timeout);
    }, [search]);

    useEffect(() => {
        setCurrentPage(1);
    }, [fechaInicio, fechaFin, debouncedSearch]);

    const fetchPagos = async (page = 1) => {
        setLoading(true);
        try {
            const params = {
                page,
                page_size: itemsPerPage,
                fecha_min: fechaInicio,
                fecha_max: fechaFin,
                search: debouncedSearch || undefined,
            };
            const res = await getPagos(params);
            setPagos(res.data.results || []);
            setTotal(res.data.count || 0);
        } catch (error) {
            if (error?.response?.status === 404 && page !== 1) {
                setCurrentPage(1);
            } else {
                console.error(error);
                showToast("Error cargando pagos. Intenta de nuevo.", "error");
            }
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchPagos(currentPage);
    }, [currentPage, debouncedSearch, fechaInicio, fechaFin]);

    const showToast = (message, type = "success") => {
        setToast({ show: true, message, type });
        setTimeout(() => setToast(prev => ({ ...prev, show: false })), 3000);
    };

    const columns = [
        { key: "id", label: "#" },
        {
            key: "prestamo_id_externo",
            label: "Préstamo",
            render: item => (
                <span className="font-semibold text-gray-800 dark:text-gray-200">
                    {item.prestamo?.id_externo ?? "-"}
                </span>
            ),
        },
        { key: "cuota_numero", label: "N° Cuota", render: item => item.cuota?.numero_cuota ?? "-" },
        {
            key: "fecha",
            label: "Fecha Pago",
            render: item => dayjs(item.fecha).format("DD/MM/YYYY"),
        },
        {
            key: "capital",
            label: "Capital",
            render: item => <span className="text-green-600 font-medium">${item.capital}</span>,
        },
        {
            key: "interes",
            label: "Interés",
            render: item => <span className="text-blue-600 font-medium">${item.interes}</span>,
        },
        {
            key: "penalidad",
            label: "Mora",
            render: item => <span className="text-red-600 font-medium">${item.penalidad}</span>,
        },
        {
            key: "tipo_pago",
            label: "Tipo",
            render: item => (
                <div className="flex justify-start">
                    <Badge color={item.tipo_pago === "IDENTIFICADO" ? "purple" : "blue"}>
                        {item.tipo_pago}
                    </Badge>

                </div>
            ),
        },
        {
            key: "creado_por",
            label: "Creado por",
            render: item => (
                <span className="text-sm text-gray-500">
                    {item.creado_por} <br />
                    <span className="text-xs text-gray-400">
                        {dayjs(item.fecha_creacion).format("DD/MM/YYYY HH:mm")}
                    </span>
                </span>
            ),
        },
        {
            key: "modificado_por",
            label: "Modificado por",
            render: item => (
                <span className="text-sm text-gray-500">
                    {item.modificado_por} <br />
                    <span className="text-xs text-gray-400">
                        {dayjs(item.fecha_modificacion).format("DD/MM/YYYY HH:mm")}
                    </span>
                </span>
            ),
        },
        {
            key: "acciones",
            label: "Acciones",
            render: item => (
                <div className="flex justify-center gap-3">
                    <Tooltip content="Editar Pago">
                        <button onClick={() => navigate(`/pagos/edit/${item.id}`)} className="text-yellow-600">
                            <Pencil size={18} />
                        </button>
                    </Tooltip>
                </div>
            ),
        },
    ];

    return (
        <div className="space-y-4">
            <div className="flex items-center justify-between">
                <h1 className="text-2xl font-bold text-gray-800 dark:text-white">Listado de Pagos</h1>
                <div className="flex items-center gap-2">
                    <Button color="green" onClick={() => navigate("/pagos/importar-no-validate")}>
                        <Upload className="mr-2 h-5 w-5" /> Importar T.E.
                    </Button>
                    <Button color="green" onClick={() => navigate("/pagos/importar-pagos")}>
                        <Upload className="mr-2 h-5 w-5" /> Importar
                    </Button>
                </div>
            </div>

            {/* Filtros */}
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <FiltroRangoFechas
                    fechaInicio={fechaInicio}
                    fechaFin={fechaFin}
                    setFechaInicio={setFechaInicio}
                    setFechaFin={setFechaFin}
                    loading={loading}
                />
                <TextInput
                    type="text"
                    placeholder="Buscar..."
                    value={search}
                    onChange={e => setSearch(e.target.value)}
                    disabled={loading}
                    className="sm:w-64"
                />
            </div>

            <div className="overflow-hidden rounded-lg border shadow-sm">
                {loading ? (
                    <div className="flex justify-center items-center p-6">
                        <Spinner size="lg" /> <span className="ml-3">Cargando pagos...</span>
                    </div>
                ) : (
                    <ReusableTable columns={columns} data={pagos} />
                )}
            </div>

            {totalPages > 1 && (
                <div className="mt-4 flex justify-center">
                    <Pagination
                        currentPage={currentPage}
                        totalPages={totalPages}
                        onPageChange={setCurrentPage}
                        showIcons
                    />
                </div>
            )}

            {toast.show && (
                <div className="fixed top-5 right-5 z-50">
                    <Toast>
                        <div
                            className={`inline-flex h-8 w-8 items-center justify-center rounded-lg ${toast.type === "success"
                                ? "bg-green-100 text-green-500"
                                : "bg-red-100 text-red-500"
                                }`}
                        ></div>
                        <div className="ml-3 text-sm">{toast.message}</div>
                    </Toast>
                </div>
            )}
        </div>
    );
}
