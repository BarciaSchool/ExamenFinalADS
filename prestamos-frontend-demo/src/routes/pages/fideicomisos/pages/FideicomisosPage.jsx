import { useEffect, useState } from "react";
import { getFideicomisos, deleteFideicomisos } from "@/api/clientes";
import ReusableTable from "@/components/Table";
import { useNavigate } from "react-router-dom";
import { Eye, Pencil, Trash2, PlusCircle, X } from "lucide-react";
import { Tooltip, Button, Pagination, TextInput, Toast } from "flowbite-react";

export default function FideicomisosPage() {
    const navigate = useNavigate();

    const [fideicomisos, setFideicomisos] = useState([]);
    const [total, setTotal] = useState(0);
    const [currentPage, setCurrentPage] = useState(1);
    const itemsPerPage = 10;

    const [search, setSearch] = useState("");
    const [debouncedSearch, setDebouncedSearch] = useState("");

    const [loading, setLoading] = useState(false);
    const [toast, setToast] = useState({ show: false, message: "", type: "success" });

    useEffect(() => {
        const timeout = setTimeout(() => setDebouncedSearch(search), 300);
        return () => clearTimeout(timeout);
    }, [search]);

    const fetchFideicomisos = async (page = 1) => {
        setLoading(true);
        try {
            const params = {
                page,
                page_size: itemsPerPage,
                search: debouncedSearch || undefined,
            };
            const res = await getFideicomisos(params);
            setFideicomisos(res.data?.results || []);
            setTotal(res.data?.count || 0);
        } catch (error) {
            if (error?.response?.status === 404 && page !== 1) {
                setCurrentPage(1);
            } else {
                console.error("Error al cargar fideicomisos", error);
                showToast("Error al cargar los fideicomisos. Intenta de nuevo.", "error");
            }
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchFideicomisos(currentPage);
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [currentPage, debouncedSearch]);

    const showToast = (message, type = "success") => {
        setToast({ show: true, message, type });
        setTimeout(() => setToast({ show: false, message: "", type: "success" }), 3000);
    };

    const handleDelete = async (item) => {
        if (confirm(`¿Estás seguro de eliminar "${item.razon_social}"?`)) {
            try {
                await deleteFideicomisos(item.id);
                showToast("Fideicomiso eliminado correctamente.");
                fetchFideicomisos(currentPage);
            } catch (error) {
                console.error("Error eliminando fideicomiso", error);
                showToast("Error al eliminar. Intenta nuevamente.", "error");
            }
        }
    };

    const columns = [
        { key: "id", label: "#" },
        { key: "razon_social", label: "Razón Social" },
        { key: "ruc", label: "RUC" },
        { key: "fecha_creacion", label: "Creado" },
        {
            key: "acciones",
            label: "Acciones",
            render: (item) => (
                <div className="flex justify-center gap-3">
                    <Tooltip content="Ver Detalle">
                        <button onClick={() => navigate(`/fideicomisos/${item.id}`)} className="text-sky-600 hover:text-sky-800">
                            <Eye size={18} />
                        </button>
                    </Tooltip>
                    <Tooltip content="Editar Fideicomiso">
                        <button onClick={() => navigate(`/fideicomisos/edit/${item.id}`)} className="text-yellow-600 hover:text-yellow-800">
                            <Pencil size={18} />
                        </button>
                    </Tooltip>
                    <Tooltip content="Eliminar Fideicomiso">
                        <button onClick={() => handleDelete(item)} className="text-red-600 hover:text-red-800">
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
                <h1 className="text-2xl font-bold text-gray-800 dark:text-white">Fideicomisos</h1>
                <Button color="green" onClick={() => navigate("/fideicomisos/create")}>
                    <PlusCircle className="mr-2 h-5 w-5" /> Nuevo Fideicomiso
                </Button>
            </div>

            <TextInput
                type="text"
                placeholder="Buscar por nombre, RUC…"
                value={search}
                onChange={(e) => {
                    setSearch(e.target.value);
                    setCurrentPage(1);
                }}
                disabled={loading}
                className="sm:max-w-xs"
            />

            <div className="overflow-hidden rounded-lg border border-gray-200 shadow-sm dark:border-gray-700">
                <ReusableTable columns={columns} data={fideicomisos} />
            </div>

            {totalPages > 1 && (
                <div className="mt-4 flex justify-center">
                    <Pagination currentPage={currentPage} totalPages={totalPages} onPageChange={setCurrentPage} showIcons />
                </div>
            )}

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
