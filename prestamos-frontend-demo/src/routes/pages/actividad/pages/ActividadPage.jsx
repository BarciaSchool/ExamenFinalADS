import { useEffect, useState } from "react";
import { getActividadesEconomicas, deleteActividadesEconomicas } from "@/api/clientes";
import { useNavigate } from "react-router-dom";
import ReusableTable from "@/components/Table";
import { Pencil, Trash2, AlertTriangle, XCircle, PlusCircle } from "lucide-react";
import { Tooltip, Button, Modal, ModalHeader, ModalBody, ModalFooter, TextInput, Pagination, Toast } from "flowbite-react";
import { useToast } from "@/contexts/ToastContext";

export default function ActividadPage() {
    const [actividades, setActividades] = useState([]);
    const [total, setTotal] = useState(0);
    const [currentPage, setCurrentPage] = useState(1);
    const itemsPerPage = 10;

    const [search, setSearch] = useState("");
    const [debouncedSearch, setDebouncedSearch] = useState("");
    const [toast, setToast] = useState({ show: false, message: "", type: "success" });
    const [modalOpen, setModalOpen] = useState(false);
    const [selectedTipo, setSelectedTipo] = useState({ id: null, nombre: "" });

    const { showToast } = useToast();
    const navigate = useNavigate();

    useEffect(() => {
        const timeout = setTimeout(() => setDebouncedSearch(search), 300);
        return () => clearTimeout(timeout);
    }, [search]);

    const fetchActividades = async (page = 1) => {
        try {
            const params = {
                page,
                page_size: itemsPerPage,
                search: debouncedSearch || undefined,
            };
            const res = await getActividadesEconomicas(params);
            setActividades(res.data.results || []);
            setTotal(res.data.count || 0);
        } catch (err) {
            if (err?.response?.status === 404 && page !== 1) {
                setCurrentPage(1);
            } else {
                showToast("Error al cargar actividades económicas", "error");
            }
        }
    };

    useEffect(() => {
        fetchActividades(currentPage);
        // eslint-disable-next-line
    }, [currentPage, debouncedSearch]);

    const openDeleteModal = (item) => {
        setSelectedTipo(item);
        setModalOpen(true);
    };

    const handleDelete = async () => {
        try {
            await deleteActividadesEconomicas(selectedTipo.id);
            showToast(`Actividad "${selectedTipo.nombre}" eliminada correctamente.`, "success");
            fetchActividades(currentPage);
        } catch (err) {
            const errorMsg = err.response?.data?.detail || "Error al eliminar la actividad económica.";
            showToast(errorMsg, "error");
        } finally {
            setModalOpen(false);
            setSelectedTipo({ id: null, nombre: "" });
        }
    };

    const columns = [
        { key: "id", label: "#" },
        { key: "nombre", label: "Nombre" },
        {
            key: "activo",
            label: "Activo",
            render: (item) => (item.activo ? "Sí" : "No"),
        },
        {
            key: "acciones",
            label: "Acciones",
            render: (item) => (
                <div className="flex justify-center gap-3">
                    <Tooltip content="Editar">
                        <button onClick={() => navigate(`/actividad/edit/${item.id}`)} className="text-yellow-600">
                            <Pencil size={18} />
                        </button>
                    </Tooltip>
                    <Tooltip content="Eliminar">
                        <button onClick={() => openDeleteModal(item)} className="text-red-600">
                            <Trash2 size={18} />
                        </button>
                    </Tooltip>
                </div>
            ),
        },
    ];

    const totalPages = Math.ceil(total / itemsPerPage);

    return (
        <div className="space-y-4">
            <div className="flex items-center justify-between">
                <h1 className="text-2xl font-bold text-gray-800 dark:text-white">Actividad Económica</h1>
                <Button color="green" onClick={() => navigate("/actividad/create")}>
                    <PlusCircle className="mr-2 h-5 w-5" /> Nueva Actividad
                </Button>
            </div>

            <TextInput
                type="text"
                placeholder="Buscar por nombre..."
                value={search}
                onChange={(e) => {
                    setSearch(e.target.value);
                    setCurrentPage(1);
                }}
                className="sm:max-w-xs"
            />

            <div className="overflow-hidden rounded-lg border border-gray-200 shadow-sm dark:border-gray-700">
                <ReusableTable columns={columns} data={actividades} />
            </div>

            {totalPages > 1 && (
                <div className="mt-4 flex justify-center">
                    <Pagination currentPage={currentPage} totalPages={totalPages} onPageChange={setCurrentPage} showIcons />
                </div>
            )}

            <Modal show={modalOpen} size="md" popup onClose={() => setModalOpen(false)}>
                <ModalHeader className="relative justify-center" />
                <ModalBody>
                    <div className="flex flex-col items-center">
                        <AlertTriangle className="mb-2 h-12 w-12 text-red-600" />
                        <h3 className="text-xl font-semibold text-gray-800 dark:text-gray-200">Confirmar Eliminación</h3>
                    </div>
                    <div className="text-center">
                        <p className="mb-5 text-lg text-gray-500 dark:text-gray-400">
                            ¿Estás seguro de que deseas eliminar la actividad{" "}
                            <span className="font-semibold text-gray-800 dark:text-white">{selectedTipo.nombre}</span>?
                        </p>
                        <p className="text-sm text-gray-500 dark:text-gray-400">Esta acción no se puede deshacer.</p>
                    </div>
                </ModalBody>
                <ModalFooter className="flex justify-center gap-4">
                    <Button color="red" onClick={handleDelete}>
                        <Trash2 className="mr-2 h-5 w-5" />
                        Sí, eliminar
                    </Button>
                    <Button color="gray" onClick={() => setModalOpen(false)}>
                        <XCircle className="mr-2 h-5 w-5" />
                        Cancelar
                    </Button>
                </ModalFooter>
            </Modal>

            {toast.show && (
                <div className="fixed right-5 top-5 z-50">
                    <Toast>
                        <div
                            className={`inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-lg ${toast.type === "success"
                                ? "bg-green-100 text-green-500"
                                : "bg-red-100 text-red-500"
                                }`}
                        />
                        <div className="ml-3 text-sm font-normal">{toast.message}</div>
                    </Toast>
                </div>
            )}
        </div>
    );
}
