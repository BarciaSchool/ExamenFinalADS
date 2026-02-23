import { TextInput, Button } from "flowbite-react";
import { X } from "lucide-react";
import dayjs from "dayjs";

export default function FiltroFechaPaginacion({
    fechaInicio,
    fechaFin,
    setFechaInicio,
    setFechaFin,
    currentPage,
    setCurrentPage,
    totalPages,
    showPagination = true,
    loading = false,
}) {
    const setDefaultProps = () => {
        setFechaInicio(dayjs().subtract(120, "day").format("YYYY-MM-DD"));
        setFechaFin(dayjs().format("YYYY-MM-DD"));
        setCurrentPage(1);
    };
    return (
        <div className="flex flex-wrap items-end mb-2 w-full justify-between gap-y-2">
            {/* Filtros de fecha (izquierda) */}
            <div className="flex gap-2 items-end">
                <div>
                    <label className="text-gray-700 dark:text-gray-300 text-sm font-medium mb-1" htmlFor="fecha-inicio">
                        Desde
                    </label>
                    <TextInput
                        id="fecha-inicio"
                        type="date"
                        value={fechaInicio}
                        onChange={e => {
                            setFechaInicio(e.target.value);
                            setCurrentPage(1);
                        }}
                        max={fechaFin || undefined}
                        className="min-w-[150px] dark:bg-slate-900"
                    />
                </div>
                <div>
                    <label className="text-gray-700 dark:text-gray-300 text-sm font-medium mb-1" htmlFor="fecha-fin">
                        Hasta
                    </label>
                    <TextInput
                        id="fecha-fin"
                        type="date"
                        value={fechaFin}
                        onChange={e => {
                            setFechaFin(e.target.value);
                            setCurrentPage(1);
                        }}
                        min={fechaInicio || undefined}
                        className="min-w-[150px] dark:bg-slate-900"
                    />
                </div>
                {(fechaInicio || fechaFin) && (
                    <Button
                        color="gray"
                        size="sm"
                        className="ml-2 flex gap-2 items-center"
                        onClick={setDefaultProps}
                        pill
                        disabled={loading}
                    >
                        <X size={18} />
                        Limpiar
                    </Button>
                )}
            </div>
            {/* Paginación (derecha) */}
            {showPagination && totalPages > 1 && (
                <div className="flex items-center gap-2">
                    <Button
                        size="xs"
                        disabled={currentPage === 1 || loading}
                        onClick={() => setCurrentPage(currentPage - 1)}
                    >
                        {"<"}
                    </Button>
                    <span className="text-sm text-gray-700 dark:text-gray-300">
                        Página <b>{currentPage}</b> de <b>{totalPages}</b>
                    </span>
                    <Button
                        size="xs"
                        disabled={currentPage === totalPages || loading}
                        onClick={() => setCurrentPage(currentPage + 1)}
                    >
                        {">"}
                    </Button>
                </div>
            )}
        </div>
    );
}
