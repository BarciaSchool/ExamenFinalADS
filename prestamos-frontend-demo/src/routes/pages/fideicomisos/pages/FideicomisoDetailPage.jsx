import { useEffect, useMemo, useState } from "react";
import { useParams } from "react-router-dom";
import { getFideicomisosById } from "@/api/clientes";
import ReusableTable from "@/components/Table";
import { Spinner, Tabs, TabItem } from "flowbite-react";

export default function FideicomisoDetailPage() {
    const { id } = useParams();
    const [fideicomiso, setFideicomiso] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        getFideicomisosById(id)
            .then((res) => setFideicomiso(res.data)) 
            .catch((err) => {
                console.error("Error al cargar fideicomiso", err);
                alert("No se pudo cargar la información del fideicomiso.");
            })
            .finally(() => setLoading(false));
    }, [id]);

    const clienteColumns = [
        { key: "id", label: "#" },
        { key: "nombre", label: "Nombre" },
        { key: "apellido", label: "Apellido" },
        { key: "identificacion", label: "Identificación" },
        { key: "correo_electronico", label: "Correo" },
        { key: "numero_celular", label: "Teléfono" },
    ];

    const adherentesYBeneficiarios = useMemo(() => {
        const a = fideicomiso?.adherentes || [];
        const b = fideicomiso?.beneficiarios || [];
        const byId = new Map();
        [...a, ...b].forEach((c) => byId.set(c.id, c));
        return Array.from(byId.values());
    }, [fideicomiso]);

    if (loading) {
        return (
            <div className="mt-20 flex justify-center">
                <Spinner size="xl" />
            </div>
        );
    }

    if (!fideicomiso) return null;

    const { razon_social, ruc, descripcion, fecha_creacion } = fideicomiso;

    return (
        <div className="mx-auto mt-8 max-w-5xl space-y-6 px-4">
            <div>
                <h1 className="mb-2 text-2xl font-bold text-gray-800 dark:text-white">Detalle del Fideicomiso</h1>
                <div className="space-y-2 text-gray-700 dark:text-gray-200">
                    <p>
                        <strong>Razón Social:</strong> {razon_social}
                    </p>
                    <p>
                        <strong>RUC:</strong> {ruc}
                    </p>
                    <p>
                        <strong>Fecha de Creación:</strong> {fecha_creacion}
                    </p>
                    <p>
                        <strong>Descripción:</strong> {descripcion || "Sin descripción"}
                    </p>
                </div>
            </div>

            <Tabs aria-label="Tabs de Fideicomiso" variant="underline">
                <TabItem active title="Constituyentes">
                    <ReusableTable columns={clienteColumns} data={fideicomiso.constituyentes || []} />
                </TabItem>

                <TabItem title="Adherentes / Beneficiarios">
                    <ReusableTable columns={clienteColumns} data={adherentesYBeneficiarios} />
                </TabItem>

                {/* Si prefieres tres pestañas separadas, descomenta: */}
                {/* 
        <TabItem title="Adherentes">
          <ReusableTable columns={clienteColumns} data={fideicomiso.adherentes || []} />
        </TabItem>
        <TabItem title="Beneficiarios">
          <ReusableTable columns={clienteColumns} data={fideicomiso.beneficiarios || []} />
        </TabItem>
        */}
            </Tabs>
        </div>
    );
}
