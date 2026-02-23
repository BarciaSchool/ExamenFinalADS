import React, { useContext } from "react";
import { Navigate } from "react-router-dom";
import { AuthContext } from "@/contexts/AuthContext";
import { Spinner } from "flowbite-react";

export default function RoleRoute({ children, allowedRoles = [] }) {
    const { user, roles, isLoading } = useContext(AuthContext);

    if (isLoading) return <Spinner />; 

    if (!user)
        return (
            <Navigate
                to="/login"
                replace
            />
        );

    if (allowedRoles.length && !allowedRoles.some((r) => roles.includes(r))) {
        return (
            <Navigate
                to="/unauthorized"
                replace
            />
        );
    }

    return children;
}
