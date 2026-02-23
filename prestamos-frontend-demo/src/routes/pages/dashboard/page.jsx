import { useEffect, useState } from "react";
import { getClientes, getFideicomisos } from "@/api/clientes";
import { getPrestamosCabNoPaginated } from "@/api/prestamos";
import { CreditCard, DollarSign, Package, TrendingUp, Users, Activity } from "lucide-react";
import { ResponsiveContainer, AreaChart, Area, Tooltip, XAxis, YAxis } from "recharts";
import { Footer } from "@/layouts/footer";
import { Spinner } from "flowbite-react";
import { useTheme } from "@/hooks/use-theme";
import { formatCurrency } from "@/utils/formatCurrency";
import FiltroRangoFechas from "@/components/FiltroRangoFechas";
import dayjs from "dayjs";

export default function DashboardPage() {
    const { theme } = useTheme();

    const [fechaInicio, setFechaInicio] = useState(dayjs().subtract(120, "day").format("YYYY-MM-DD"));
    const [fechaFin, setFechaFin] = useState(dayjs().format("YYYY-MM-DD"));
    const [clientesCount, setClientesCount] = useState(0);
    const [prestamos, setPrestamos] = useState([]);
    const [fideicomisos, setFideicomisos] = useState([]);
    const [overviewData, setOverviewData] = useState([]);

    const [loadingClientes, setLoadingClientes] = useState(true);
    const [loadingPrestamos, setLoadingPrestamos] = useState(true);
    const [loadingFideicomisos, setLoadingFideicomisos] = useState(true);

    const cargarDatos = async () => {
        try {
            setLoadingClientes(true);
            setLoadingPrestamos(true);
            setLoadingFideicomisos(true);

            const prestamosParams = {
                fecha_min: fechaInicio,
                fecha_max: fechaFin,
            };

            const [clientesRes, prestamosRes, fideicomisosRes] = await Promise.all([
                getClientes(),
                getPrestamosCabNoPaginated(prestamosParams),
                getFideicomisos()
            ]);

            const prestamosData = Array.isArray(prestamosRes.data)
                ? prestamosRes.data
                : prestamosRes.data.results || [];

            setClientesCount(clientesRes.data.count);
            setPrestamos(prestamosData);
            setFideicomisos(fideicomisosRes.data.results);

            generarOverview(prestamosData);
        } catch (error) {
            console.error("Error cargando datos del dashboard:", error);
        } finally {
            setLoadingClientes(false);
            setLoadingPrestamos(false);
            setLoadingFideicomisos(false);
        }
    };

    const generarOverview = (prestamosList) => {
        const resumen = prestamosList.reduce((acc, p) => {
            const mes = dayjs(p.fecha_inicio).format("YYYY-MM");
            acc[mes] = (acc[mes] || 0) + parseFloat(p.monto_inicial);
            return acc;
        }, {});

        const resultado = Object.entries(resumen)
            .sort(([a], [b]) => a.localeCompare(b))
            .map(([mes, total]) => ({
                name: mes,
                total: Number(total.toFixed(2)),
            }));

        setOverviewData(resultado);
    };

    const totalSaldoPendiente = prestamos.reduce((acc, p) => acc + parseFloat(p.saldo_capital || 0), 0);
    const totalInteresFecha = prestamos.reduce((acc, p) => acc + parseFloat(p.saldo_interes || 0), 0);
    const totalMontoColocado = prestamos.reduce((acc, p) => acc + parseFloat(p.monto_inicial || 0), 0);
    const promedioSaldoPorCliente = clientesCount > 0 ? totalSaldoPendiente / clientesCount : 0;

    useEffect(() => {
        cargarDatos();
    }, []);

    useEffect(() => {
        cargarDatos();
        // eslint-disable-next-line
    }, [fechaInicio, fechaFin]);

    return (
        <div className="flex flex-col gap-y-4">
            <h1 className="title text-gray-800 dark:text-white">Dashboard</h1>
            <FiltroRangoFechas
                fechaInicio={fechaInicio}
                fechaFin={fechaFin}
                setFechaInicio={setFechaInicio}
                setFechaFin={setFechaFin}
                loading={loadingPrestamos || loadingClientes || loadingFideicomisos}
            />

            <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
                <DashboardCard title="Total Clientes" icon={<Users size={26} />} value={clientesCount} loading={loadingClientes} color="blue" />
                <DashboardCard title="Total Fideicomisos" icon={<Package size={26} />} value={fideicomisos.length} loading={loadingFideicomisos} color="green" />
                <DashboardCard title="Total Préstamos" icon={<CreditCard size={26} />} value={prestamos.length} loading={loadingPrestamos} color="purple" />
                <DashboardCard title="Saldo Pendiente" icon={<DollarSign size={26} />} value={formatCurrency(totalSaldoPendiente)} loading={loadingPrestamos} color="yellow" />
                <DashboardCard title="Interés a la Fecha" icon={<DollarSign size={26} />} value={formatCurrency(totalInteresFecha)} loading={loadingPrestamos} color="yellow" />
                <DashboardCard title="Monto Colocado" icon={<TrendingUp size={26} />} value={formatCurrency(totalMontoColocado)} loading={loadingPrestamos} color="indigo" />
                <DashboardCard title="Promedio Saldo x Cliente" icon={<Activity size={26} />} value={formatCurrency(promedioSaldoPorCliente)} loading={loadingPrestamos || loadingClientes} color="pink" />
            </div>

            <div className="card col-span-1 md:col-span-2 lg:col-span-4">
                <div className="card-header">
                    <p className="card-title">Colocaciones por mes</p>
                </div>
                <div className="card-body p-0">
                    <ResponsiveContainer width="100%" height={300}>
                        <AreaChart data={overviewData}>
                            <defs>
                                <linearGradient id="colorTotal" x1="0" y1="0" x2="0" y2="1">
                                    <stop offset="5%" stopColor="#2563eb" stopOpacity={0.8} />
                                    <stop offset="95%" stopColor="#2563eb" stopOpacity={0} />
                                </linearGradient>
                            </defs>
                            <Tooltip cursor={false} formatter={(value) => formatCurrency(Number(value))} />
                            <XAxis dataKey="name" strokeWidth={0} stroke={theme === "light" ? "#475569" : "#94a3b8"} tickMargin={6} tick={{ fontSize: 10 }} />
                            <YAxis dataKey="total" strokeWidth={0} stroke={theme === "light" ? "#475569" : "#94a3b8"} tickFormatter={(value) => formatCurrency(Number(value))} tickMargin={6} tick={{ fontSize: 10 }} />
                            <Area type="monotone" dataKey="total" stroke="#2563eb" fillOpacity={1} fill="url(#colorTotal)" />
                        </AreaChart>
                    </ResponsiveContainer>
                </div>
            </div>

            <Footer />
        </div>
    );
}

function DashboardCard({ title, icon, value, loading, color }) {
    return (
        <div className="card">
            <div className="card-header">
                <div className={`w-fit rounded-lg bg-${color}-500/20 p-2 text-${color}-500 dark:bg-${color}-600/20 dark:text-${color}-600`}>
                    {icon}
                </div>
                <p className="card-title">{title}</p>
            </div>
            <div className="card-body bg-slate-100 dark:bg-slate-950">
                {loading ? (
                    <div className="flex justify-center py-6">
                        <Spinner size="lg" />
                    </div>
                ) : (
                    <p className="text-3xl font-bold text-gray-800 dark:text-white">{value}</p>
                )}
            </div>
        </div>
    );
}
