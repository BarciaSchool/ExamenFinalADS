import { useEffect, useState } from "react";
import { getEmpresas, deleteEmpresas } from "@/api/clientes";
import ReusableTable from "@/components/Table";
import { Pencil, Trash2, AlertTriangle, XCircle, PlusCircle } from "lucide-react";
import { Button, Tooltip, Modal, ModalHeader, ModalBody, ModalFooter, TextInput, Pagination, Toast } from "flowbite-react";
import { useNavigate } from "react-router-dom";
import { useToast } from "@/contexts/ToastContext";

export default function EmpresaPage() {
    const [empresas, setEmpresas] = useState([]);
    const [total, setTotal] = useState(0);
    const [currentPage, setCurrentPage] = useState(1);
    const itemsPerPage = 10;

    const [search, setSearch] = useState("");
    const [debouncedSearch, setDebouncedSearch] = useState("");

    const [modalOpen, setModalOpen] = useState(false);
    const [selectedEmpresa, setSelectedEmpresa] = useState({ id: null, razon_social: "" });

    const { showToast } = useToast();
    const navigate = useNavigate();

    useEffect(() => {
        const timeout = setTimeout(() => setDebouncedSearch(search), 300);
        return () => clearTimeout(timeout);
    }, [search]);

    const fetchEmpresas = async (page = 1) => {
        try {
            const params = {
                page,
                page_size: itemsPerPage,
                search: debouncedSearch || undefined,
            };
            const res = await getEmpresas(params);
            setEmpresas(res.data?.results || []);
            setTotal(res.data?.count || 0);
        } catch (error) {
            if (error?.response?.status === 404 && page !== 1) {
                setCurrentPage(1);
            } else {
                showToast("Error al cargar empresas. Intenta nuevamente.", "error");
            }
        }
    };

    useEffect(() => {
        fetchEmpresas(currentPage);
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [currentPage, debouncedSearch]);

    const openDeleteModal = (item) => {
        setSelectedEmpresa(item);
        setModalOpen(true);
    };

    const handleDelete = async () => {
        try {
            await deleteEmpresas(selectedEmpresa.id);
            showToast(`Empresa "${selectedEmpresa.razon_social}" eliminada correctamente.`, "success");
            fetchEmpresas(currentPage);
        } catch (error) {
            showToast(error.response?.data?.detail || "Error al eliminar la empresa.", "error");
        } finally {
            setModalOpen(false);
            setSelectedEmpresa({ id: null, razon_social: "" });
        }
    };

    const columns = [
        { key: "id", label: "#" },
        { key: "ruc", label: "RUC" },
        { key: "razon_social", label: "Razón Social" },
        { key: "correo", label: "Correo" },
        {
            key: "acciones",
            label: "Acciones",
            render: (item) => (
                <div className="flex justify-center gap-3">
                    <Tooltip content="Editar">
                        <button onClick={() => navigate(`/empresas/edit/${item.id}`)} className="text-yellow-600">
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
                <h1 className="text-2xl font-bold text-gray-800 dark:text-white">Empresas</h1>
                <Button color="green" onClick={() => navigate("/empresas/create")}>
                    <PlusCircle className="mr-2 h-5 w-5" /> Nueva Empresa
                </Button>
            </div>

            <TextInput
                type="text"
                placeholder="Buscar por razón social, RUC..."
                value={search}
                onChange={(e) => {
                    setSearch(e.target.value);
                    setCurrentPage(1);
                }}
                disabled={false}
                className="sm:max-w-xs"
            />

            <div className="overflow-hidden rounded-lg border border-gray-200 shadow-sm dark:border-gray-700">
                <ReusableTable columns={columns} data={empresas} />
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
                            ¿Deseas eliminar la empresa
                            <span className="font-semibold text-gray-800 dark:text-white"> {selectedEmpresa.razon_social}</span>?
                        </p>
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
        </div>
    );
}
