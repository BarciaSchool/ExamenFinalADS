import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { getClienteById } from "@/api/clientes";
import useClienteFormOptions from "@/hooks/useClienteFormOptions";
import { Card, Button } from "flowbite-react";

export default function DetalleClientePage() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [cliente, setCliente] = useState(null);

    const { tiposIdentificacion, empresas, actividadesEconomicas, fideicomisos } = useClienteFormOptions();

    useEffect(() => {
        if (id) {
            getClienteById(id).then((res) => setCliente(res.data));
        }
    }, [id]);

    const getNombre = (lista, id) => lista.find((item) => item.id === id)?.nombre || "NA";
    const getRazonSocial = (lista, id) => lista.find((item) => item.id === id)?.razon_social || "NA";
    const display = (valor) => valor ? "Sí" : "No";

    if (!cliente) return <p className="mt-4 text-center text-gray-800 dark:text-white">Cargando cliente...</p>;

    const InfoItem = ({ label, value }) => (
        <div>
            <p className="font-medium text-gray-500 dark:text-gray-400">{label}</p>
            <p className="text-lg font-semibold text-gray-800 dark:text-white">{value}</p>
        </div>
    );

    return (
        <div className="mx-auto mt-8 max-w-3xl">
            <Card>
                <div className="mb-4 flex items-center justify-between">
                    <h2 className="text-2xl font-bold text-gray-800 dark:text-white">Detalle del Cliente</h2>
                    <Button color="gray" onClick={() => navigate("/clientes")}>Volver</Button>
                </div>

                <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                    <InfoItem label="Identificación" value={cliente.identificacion || "NA"} />
                    <InfoItem label="Nombre" value={cliente.nombre || "NA"} />
                    <InfoItem label="Apellido" value={cliente.apellido || "NA"} />
                    <InfoItem label="Correo electrónico" value={cliente.correo_electronico || "NA"} />
                    <InfoItem label="Teléfono" value={cliente.numero_celular || "NA"} />
                    <InfoItem label="Dirección" value={cliente.direccion || "NA"} />
                    <InfoItem label="Empresa" value={getRazonSocial(empresas, cliente.empresa)} />
                    <InfoItem label="Actividad Económica" value={getNombre(actividadesEconomicas, cliente.actividad_economica)} />
                    <InfoItem label="Fideicomiso" value={cliente.fideicomiso?.razon_social || "NA"} />
                    <InfoItem label="Tipo de Identificación" value={getNombre(tiposIdentificacion, cliente.tipo_identificacion)} />
                    <InfoItem label="Constituyente" value={display(cliente.constituyente)} />
                    <InfoItem label="Constituyente Adhente" value={display(cliente.constituyente_adhente)} />
                    <InfoItem label="Constituyente Beneficiario" value={display(cliente.constituyente_beneficiario)} />
                </div>
            </Card>
        </div>
    );
}