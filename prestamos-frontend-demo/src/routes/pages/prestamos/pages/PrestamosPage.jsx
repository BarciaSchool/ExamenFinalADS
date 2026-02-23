import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import dayjs from "dayjs";
import { TextInput, Button, Tooltip, Modal, ModalHeader, ModalBody, ModalFooter } from "flowbite-react";
import { Pagination } from "flowbite-react";
import { Eye, Pencil, Trash2, DollarSign, CalendarDays, PlusCircle, AlertTriangle, XCircle, Upload } from "lucide-react";

import { getPrestamosCab, deletePrestamo } from "@/api/prestamos";
import ReusableTable from "@/components/Table";
import FiltroRangoFechas from "@/components/FiltroRangoFechas";
import { useHasRole } from "@/hooks/useHasRole";
import { NEGOCIOS } from "@/constants";
import { useToast } from "@/contexts/ToastContext";

export default function PrestamoPage() {
    const navigate = useNavigate();
    const { showToast } = useToast();

    const canCreate = useHasRole(NEGOCIOS);
    const canEdit = useHasRole(NEGOCIOS);
    const canDelete = useHasRole(NEGOCIOS);

    const [prestamos, setPrestamos] = useState([]);
    const [total, setTotal] = useState(0);
    const itemsPerPage = 10;

    const [currentPage, setCurrentPage] = useState(1);
    const totalPages = Math.ceil(total / itemsPerPage);

    const [fechaInicio, setFechaInicio] = useState(dayjs().subtract(120, "day").format("YYYY-MM-DD"));
    const [fechaFin, setFechaFin] = useState(dayjs().format("YYYY-MM-DD"));

    const [search, setSearch] = useState("");
    const [debouncedSearch, setDebouncedSearch] = useState("");

    const [loading, setLoading] = useState(false);
    const [modalOpen, setModalOpen] = useState(false);
    const [selectedPrestamo, setSelectedPrestamo] = useState({ id: null, id_externo: "" });

    useEffect(() => {
        const t = setTimeout(() => setDebouncedSearch(search), 300);
        return () => clearTimeout(t);
    }, [search]);

    useEffect(() => {
        setCurrentPage(1);
    }, [fechaInicio, fechaFin]);

    const fetchPrestamos = async (page = 1) => {
        setLoading(true);
        try {
            const params = {
                page,
                page_size: itemsPerPage,
                fecha_min: fechaInicio,
                fecha_max: fechaFin,
                search: debouncedSearch || undefined, 
            };
            const res = await getPrestamosCab(params);
            setPrestamos(res.data?.results || []);
            setTotal(res.data?.count || 0);
        } catch (error) {
            if (error?.response?.status === 404 && page !== 1) {
                setCurrentPage(1);
            }
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchPrestamos(currentPage);
    }, [currentPage, debouncedSearch, fechaInicio, fechaFin]);

    const onSearchChange = (e) => {
        setSearch(e.target.value);
        setCurrentPage(1); 
    };

    const openDeleteModal = (item) => {
        setSelectedPrestamo(item);
        setModalOpen(true);
    };

    const handleDelete = async () => {
        try {
            await deletePrestamo(selectedPrestamo.id);
            showToast("Préstamo eliminado correctamente.", "success");
            fetchPrestamos(currentPage);
        } catch (error) {
            const detail = error?.response?.data?.detail || "Error desconocido al eliminar.";
            showToast(detail, "error");
        } finally {
            setModalOpen(false);
            setSelectedPrestamo({ id: null, id_externo: "" });
        }
    };

    const columns = [
        { key: "id", label: "#", render: (item) => <div className="flex items-center justify-start">{item.id}</div> },
        { key: "id_externo", label: "ID Externo", render: (item) => <div className="flex items-center justify-start">{item.id_externo}</div> },
        { key: "monto_inicial", label: "Monto Inicial", render: (item) => <div className="flex items-center justify-start gap-1"><DollarSign size={16} />{item.monto_inicial}</div> },
        { key: "tasa_interes_anual", label: "Interés Anual (%)", render: (item) => <div className="flex items-center justify-start">{item.tasa_interes_anual}%</div> },
        { key: "plazo_meses", label: "Plazo (meses)", render: (item) => <div className="flex items-center justify-start">{item.plazo_meses}</div> },
        { key: "fecha_inicio", label: "Fecha Inicio", render: (item) => <div className="flex items-center justify-start gap-1"><CalendarDays size={16} />{item.fecha_inicio}</div> },
        { key: "estado", label: "Estado", render: (item) => <div className="flex items-center justify-start">{item.estado_display}</div> },
        { key: "saldo_pendiente", label: "Saldo Pendiente", render: (item) => <div className="flex items-center justify-start gap-1"><DollarSign size={16} />{item.saldo_capital}</div> },
        {
            key: "acciones",
            label: "Acciones",
            render: (item) => (
                <div className="flex justify-start gap-3">
                    <Tooltip content="Ver Detalle">
                        <button onClick={() => navigate(`/prestamos/detail/${item.id}`)} className="text-sky-600">
                            <Eye size={18} />
                        </button>
                    </Tooltip>
                    {canEdit && (
                        <>
                            <Tooltip content="Editar Préstamo">
                                <button onClick={() => navigate(`/prestamos/edit/${item.id}`)} className="text-yellow-600">
                                    <Pencil size={18} />
                                </button>
                            </Tooltip>
                            <Tooltip content="Eliminar Préstamo">
                                <button onClick={() => openDeleteModal(item)} className="text-red-600">
                                    <Trash2 size={18} />
                                </button>
                            </Tooltip>
                        </>
                    )}
                </div>
            ),
        },
    ];

    return (
        <div className="space-y-4">
            {/* encabezado */}
            <div className="flex items-center justify-between">
                <h1 className="text-2xl font-bold text-gray-800 dark:text-white">Listado de Préstamos</h1>
                <div className="flex items-center gap-2">
                    {canCreate && (
                        <>
                            <Button color="green" onClick={() => navigate("/prestamos/importar-cuotas")}>
                                <Upload className="mr-2 h-5 w-5" /> Importar T.E.
                            </Button>
                            <Button color="green" onClick={() => navigate("/prestamos/importar-prestamos")}>
                                <Upload className="mr-2 h-5 w-5" /> Importar
                            </Button>
                            <Button color="green" onClick={() => navigate("/prestamos/create")}>
                                <PlusCircle className="mr-2 h-5 w-5" /> Crear
                            </Button>
                        </>
                    )}
                </div>
            </div>

            {/* búsqueda + fechas + paginación */}
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">


                <FiltroRangoFechas
                    fechaInicio={fechaInicio}
                    fechaFin={fechaFin}
                    setFechaInicio={setFechaInicio}
                    setFechaFin={setFechaFin}
                />

            </div>
            <TextInput
                type="text"
                placeholder="Buscar por cliente, identificación, ID externo…"
                value={search}
                onChange={onSearchChange}
            />
            {/* tabla */}
            <div className="overflow-hidden rounded-lg border border-gray-200 shadow-sm dark:border-gray-700">
                <ReusableTable columns={columns} data={prestamos} />
            </div>

            {/* paginación (opcional si FiltroFechaPaginacion ya la incluye) */}
            {!loading && totalPages > 1 && (
                <div className="mt-4 flex justify-start">
                    <Pagination currentPage={currentPage} totalPages={totalPages} onPageChange={setCurrentPage} showIcons />
                </div>
            )}

            {/* modal eliminar */}
            <Modal show={modalOpen} size="md" popup onClose={() => setModalOpen(false)}>
                <ModalHeader className="relative justify-start" />
                <ModalBody>
                    <div className="flex flex-col items-center">
                        <AlertTriangle className="mb-2 h-12 w-12 text-red-600" />
                        <h3 className="text-xl font-semibold text-gray-800 dark:text-gray-200">Confirmar Eliminación</h3>
                    </div>
                    <div className="text-center">
                        <p className="mb-5 text-lg text-gray-500 dark:text-gray-400">
                            ¿Deseas eliminar el préstamo{" "}
                            <span className="font-semibold text-gray-800 dark:text-white">{selectedPrestamo.id_externo}</span>?
                        </p>
                    </div>
                </ModalBody>
                <ModalFooter className="flex justify-start gap-4">
                    <Button color="red" onClick={handleDelete} disabled={loading}>
                        <Trash2 className="mr-2 h-5 w-5" />
                        Sí, eliminar
                    </Button>
                    <Button color="gray" onClick={() => setModalOpen(false)} disabled={loading}>
                        <XCircle className="mr-2 h-5 w-5" />
                        Cancelar
                    </Button>
                </ModalFooter>
            </Modal>
        </div>
    );
}
