import { useEffect, useState } from "react";
import { getAllClientes } from "../api/clientes"; 

export function useFideicomisoForm() {
  const [clientes, setClientes] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getAllClientes()
      .then((res) => setClientes(res.data))
      .catch((err) => console.error("Error al cargar clientes", err))
      .finally(() => setLoading(false));
  }, []);

  return { clientes, loading };
}
