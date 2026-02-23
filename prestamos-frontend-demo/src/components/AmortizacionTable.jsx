import { Badge } from "flowbite-react";
import ReusableTable from "@/components/Table";

export default function AmortizacionTable({ cuotas, onPagar }) {
    const columns = [
        {
            key: "numero_cuota",
            label: "#",
            render: (c) => (
                <div className="justify-center rounded bg-yellow-100 px-2 py-1 text-center text-gray-900 dark:bg-yellow-800 dark:text-yellow-300">
                    {c.numero_cuota}
                </div>
            ),
        },
        {
            key: "fecha_vencimiento",
            label: "Vencimiento",
            render: (c) => {
                if (!c.fecha_vencimiento) return <div className="rounded bg-yellow-100 px-2 py-1 text-gray-900 dark:bg-yellow-800 dark:text-yellow-300 text-center">=</div>;

                const partes = c.fecha_vencimiento.split("-");
                const anio = partes[0];
                const mes = partes[1];
                const dia = partes[2].slice(0, 2); 

                return (
                    <div className="rounded bg-yellow-100 px-2 py-1 text-center text-gray-900 dark:bg-yellow-800 dark:text-yellow-300">
                        {dia.padStart(2, "0")}/{mes.padStart(2, "0")}/{anio.slice(-2)}
                    </div>
                );
            },
        },

        {
            key: "saldo_inicial",
            label: "Saldo Inicial",
            render: (c) => (
                <div className="justify-center rounded bg-yellow-100 px-2 py-1 text-center text-gray-900 dark:bg-yellow-800 dark:text-yellow-300">
                    ${c.saldo_inicial}
                </div>
            ),
        },
        {
            key: "cuota",
            label: "Cuota",
            render: (c) => (
                <div className="justify-center rounded bg-yellow-100 px-2 py-1 text-center text-gray-900 dark:bg-yellow-800 dark:text-yellow-300">
                    ${c.cuota}
                </div>
            ),
        },
        {
            key: "interes_actual",
            label: "Interés",
            render: (c) => (
                <div className="rounded bg-yellow-100 px-2 py-1 text-center text-gray-900 dark:bg-yellow-800 dark:text-yellow-300">
                    ${c.interes_actual}
                </div>
            ),
        },
       
        {
            key: "capital_amortizado",
            label: "Capital Amortizado",
            render: (c) => (
                <div className="rounded bg-yellow-100 px-2 py-1 text-center text-gray-900 dark:bg-yellow-800 dark:text-yellow-300">
                    ${c.capital_amortizado}
                </div>
            ),
        },
    
        {
            key: "penalidad",
            label: "Mora",
            render: (c) => (
                <div className="rounded bg-yellow-100 px-2 py-1 text-center text-gray-900 dark:bg-yellow-800 dark:text-yellow-300">
                    ${c.penalidad}
                </div>
            ),
        },

        {
            key: "estado",
            label: "Estado",
            render: (c) => (
                <Badge
                    color={c.estado === "PAGADA" ? "success" : c.estado === "PENDIENTE" ? "warning" : "gray"}
                    className="justify-center px-2 py-0.5 text-xs"
                >
                    {c.estado}
                </Badge>
            ),
        },
        {
            key: "acciones",
            label: "Acciones",
            render: (c) =>
                c.mostrar_boton && (
                    <button
                        onClick={() => onPagar(c)} 
                        className="justify-center rounded bg-blue-600 px-2 py-1 text-white hover:bg-blue-700"
                    >
                        Pagar
                    </button>
                ),
        },
    ];

    return (
        <div className="overflow-x-auto">
            <ReusableTable
                columns={columns}
                data={cuotas}
            />
        </div>
    );
}
