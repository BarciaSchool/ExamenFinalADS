import React, { useContext } from "react";
import { Navigate } from "react-router-dom";
import { Spinner } from "flowbite-react";
import { AuthContext } from "@/contexts/AuthContext";
import { useFideicomiso } from "@/contexts/FideicomisoContext";

export default function PrivateRoute({ children }) {
    const { user, isLoading } = useContext(AuthContext);
    const { selectedFideicomiso } = useFideicomiso();

    if (isLoading) return <div className="flex justify-center p-10"><Spinner size="xl" /></div>;

    if (!user) return <Navigate to="/login" replace />;

    if (!selectedFideicomiso) return <Navigate to="/seleccionar-fideicomiso" replace />;

    return children;
}
