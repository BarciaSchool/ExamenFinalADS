import { TextInput, Button } from "flowbite-react";
import { X } from "lucide-react";
import dayjs from "dayjs";

export default function FiltroRangoFechas({
    fechaInicio,
    fechaFin,
    setFechaInicio,
    setFechaFin,
    loading = false,
    showClear = true,
    defaultRange = 30, 
}) {
    return (
        <div className="flex flex-wrap gap-2 items-end mb-4">
            <div>
                <label className="text-gray-700 dark:text-gray-300 text-sm font-medium mb-1" htmlFor="fecha-inicio">
                    Desde
                </label>
                <TextInput
                    id="fecha-inicio"
                    type="date"
                    value={fechaInicio}
                    onChange={e => setFechaInicio(e.target.value)}
                    max={fechaFin || undefined}
                    className="min-w-[150px] dark:bg-slate-900"
                    color="gray"
                    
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
                    onChange={e => setFechaFin(e.target.value)}
                    min={fechaInicio || undefined}
                    className="min-w-[150px] dark:bg-slate-900"
                    color="gray"
                    
                />
            </div>
            {showClear && (fechaInicio || fechaFin) && (
                <Button
                    color="gray"
                    size="sm"
                    className="ml-2 flex gap-2 items-center"
                    onClick={() => {
                        setFechaInicio(dayjs().subtract(defaultRange, "day").format("YYYY-MM-DD"));
                        setFechaFin(dayjs().format("YYYY-MM-DD"));
                    }}
                    pill
                    
                >
                    <X size={18} />
                    Limpiar
                </Button>
            )}
        </div>
    );
}
