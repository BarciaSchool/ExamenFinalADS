import { useEffect, useState } from "react";
import { getClientes, deleteCliente } from "@/api/clientes";
import ReusableTable from "@/components/Table";
import { TextInput, Button, Modal, ModalHeader, ModalBody, ModalFooter, Tooltip, Pagination } from "flowbite-react";
import { useNavigate } from "react-router-dom";
import { useToast } from "@/contexts/ToastContext";
import { Pencil, Eye, Trash2, AlertTriangle, XCircle, PlusCircle, Upload } from "lucide-react";

export default function ClientesPage() {
    const [clientes, setClientes] = useState([]);
    const [total, setTotal] = useState(0);
    const [currentPage, setCurrentPage] = useState(1);
    const itemsPerPage = 10;

    const [search, setSearch] = useState("");
    const [debouncedSearch, setDebouncedSearch] = useState(search);

    const [selectedCliente, setSelectedCliente] = useState({ id: null, nombre: "" });
    const [modalOpen, setModalOpen] = useState(false);
    const navigate = useNavigate();
    const { showToast } = useToast();

    useEffect(() => {
        const t = setTimeout(() => setDebouncedSearch(search), 300);
        return () => clearTimeout(t);
    }, [search]);

    const fetchClientes = async (page = 1, currentSearch = "") => {
        const res = await getClientes({ page, page_size: itemsPerPage, search: currentSearch });
        setClientes(res.data.results || []);
        setTotal(res.data.count || 0);
    };

    useEffect(() => {
        fetchClientes(currentPage, debouncedSearch);
        // eslint-disable-next-line
    }, [currentPage, debouncedSearch]);

    const onSearchChange = (e) => {
        setSearch(e.target.value);
        setCurrentPage(1);
    };

    const columns = [
        { key: "id", label: "#" },
        {
            key: "identificacion",
            label: "Identificación",
            render: (c) => (
                <span>
                    <strong>{c.tipo_identificacion?.nombre?.slice(0, 1)}</strong> {c.identificacion}
                </span>
            ),
        },
        { key: "nombre", label: "Nombre" },
        { key: "apellido", label: "Apellido" },
        { key: "correo_electronico", label: "Email" },
        { key: "numero_celular", label: "Teléfono" },
        {
            key: "acciones",
            label: "Acciones",
            render: (c) => (
                <div className="flex items-center justify-center gap-x-4">
                    <Tooltip content="Ver Detalle">
                        <button onClick={() => navigate(`/clientes/detail/${c.id}`)} className="text-sky-600">
                            <Eye size={18} />
                        </button>
                    </Tooltip>
                    <Tooltip content="Editar Cliente">
                        <button onClick={() => navigate(`/clientes/edit/${c.id}`)} className="text-yellow-600">
                            <Pencil size={18} />
                        </button>
                    </Tooltip>
                    <Tooltip content="Eliminar Cliente">
                        <button
                            onClick={() => {
                                setSelectedCliente({ id: c.id, nombre: `${c.nombre} ${c.apellido}` });
                                setModalOpen(true);
                            }}
                            className="text-red-600"
                        >
                            <Trash2 size={18} />
                        </button>
                    </Tooltip>
                </div>
            ),
        },
    ];

    const totalPages = Math.max(1, Math.ceil(total / itemsPerPage));

    const handleDelete = async () => {
        try {
            await deleteCliente(selectedCliente.id);
            showToast(`Cliente "${selectedCliente.nombre}" eliminado correctamente.`, "success");
            fetchClientes(currentPage, debouncedSearch);
        } catch (err) {
            showToast(err.response?.data?.detail || "Error al eliminar el cliente.", "error");
        } finally {
            setModalOpen(false);
            setSelectedCliente({ id: null, nombre: "" });
        }
    };

    return (
        <div className="space-y-4">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-semibold text-gray-800 dark:text-white">Gestión de Clientes</h1>
                    <p className="text-sm text-gray-600 dark:text-gray-400">Visualiza, edita o elimina clientes registrados.</p>
                </div>
                <div className="flex items-center gap-2">
                    <Button color="green" onClick={() => navigate("/clientes/importar")}>
                        <Upload className="mr-2 h-5 w-5" /> Importar
                    </Button>
                    <Button color="green" onClick={() => navigate("/clientes/create")}>
                        <PlusCircle className="mr-2 h-5 w-5" /> Crear
                    </Button>
                </div>
            </div>

            {/* Barra de búsqueda (server-side) */}
            <TextInput
                type="text"
                placeholder="Buscar..."
                value={search}
                onChange={onSearchChange}
            />

            <ReusableTable columns={columns} data={clientes} />

            {clientes.length > 0 ? (
                <div className="flex justify-center mt-4">
                    <Pagination
                        currentPage={currentPage}
                        totalPages={totalPages}
                        onPageChange={setCurrentPage}
                        showIcons
                    />
                </div>
            ) : (
                <p className="text-center text-gray-500 dark:text-gray-400 mt-4">
                    No hay clientes registrados.
                </p>
            )}

            {/* Modal igual que antes */}
            <Modal show={modalOpen} size="md" popup onClose={() => setModalOpen(false)}>
                <ModalHeader className="relative justify-center" />
                <ModalBody>
                    <div className="flex flex-col items-center">
                        <AlertTriangle className="mb-2 h-12 w-12 text-red-600" />
                        <h3 className="text-xl font-semibold text-gray-800 dark:text-gray-200">Confirmar Eliminación</h3>
                    </div>
                    <div className="text-center">
                        <p className="mb-5 text-lg text-gray-500 dark:text-gray-400">
                            ¿Estás seguro de que deseas eliminar al cliente
                            <span className="font-semibold text-gray-800 dark:text-white"> {selectedCliente.nombre}</span>?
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
