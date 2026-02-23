import { useEffect, useState } from "react";
import { getClientes,getTiposIdentificacion, getEmpresas, getActividadesEconomicas,getFideicomisos } from "../api/clientes";


export default function useClienteFormOptions() {
  const [options, setOptions] = useState({
    tiposIdentificacion: [],
    empresas: [],
    actividadesEconomicas: [],
    fideicomisos: [],
  });

  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchOptions = async () => {
      try {
        const [tipos, empresas, actividades, fideicomisos] = await Promise.all([
          getTiposIdentificacion(),
          getEmpresas(),
          getActividadesEconomicas(),
          getFideicomisos(),
        ]);

        setOptions({
          tiposIdentificacion: tipos.data.results,
          empresas: empresas.data.results,
          actividadesEconomicas: actividades.data.results,
          fideicomisos: fideicomisos.data.results,
        });
      } catch (error) {
        console.error("Error al cargar opciones del formulario:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchOptions();
  }, []);

  return { ...options, loading };
}
