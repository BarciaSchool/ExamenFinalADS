import { useContext } from "react";
import { AuthContext } from "@/contexts/AuthContext";

export function useHasRole(requiredRoles) {
    const { roles } = useContext(AuthContext);
    if (!roles || roles.length === 0) return false;

    const required = Array.isArray(requiredRoles) ? requiredRoles : [requiredRoles];
    return required.some(role => roles.includes(role));
}
