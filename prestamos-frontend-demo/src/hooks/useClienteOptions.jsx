import { useEffect, useState } from "react";
import { getAllClientes } from "@/api/clientes";

export default function useClienteOptions() {
    const [options, setOptions] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        getAllClientes()
            .then((res) => {
                const formattedOptions = res.data.map((cliente) => ({
                    value: cliente.id,
                    label: `${cliente.nombre} ${cliente.apellido}`,
                }));
                setOptions(formattedOptions);
            })
            .catch((err) => console.error("Error al cargar clientes", err))
            .finally(() => setLoading(false));
    }, []);

    return { options, loading };
}
