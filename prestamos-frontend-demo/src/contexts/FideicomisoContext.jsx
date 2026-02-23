import { createContext, useContext, useEffect, useState } from "react";
import { getFideicomisos } from "../api/clientes";
import { AuthContext } from "@/contexts/AuthContext";

const FideicomisoContext = createContext();

export const FideicomisoProvider = ({ children }) => {
    const { user, isLoading: authLoading } = useContext(AuthContext);
    const [fideicomisos, setFideicomisos] = useState([]);
    const [selectedFideicomiso, setSelectedFideicomiso] = useState(null);

    useEffect(() => {
        const saved = localStorage.getItem("selectedFideicomiso");
        if (saved) {
            setSelectedFideicomiso(Number(saved));
        }
    }, []);

    useEffect(() => {
        if (!authLoading && !user) {
            setSelectedFideicomiso(null);
            setFideicomisos([]);
            localStorage.removeItem("selectedFideicomiso");
        }
    }, [authLoading, user]);

    useEffect(() => {
        if (!authLoading && user) {
            getFideicomisos()
                .then((res) => {
                    setFideicomisos(res.data.results);
                })
                .catch((err) => console.error("Error cargando fideicomisos", err));
        }
    }, [authLoading, user]);

    useEffect(() => {
        if (selectedFideicomiso !== null) {
            localStorage.setItem("selectedFideicomiso", selectedFideicomiso.toString());
        }
    }, [selectedFideicomiso]);

    return (
        <FideicomisoContext.Provider value={{ fideicomisos, selectedFideicomiso, setSelectedFideicomiso }}>
            {children}
        </FideicomisoContext.Provider>
    );
};

export const useFideicomiso = () => useContext(FideicomisoContext);
