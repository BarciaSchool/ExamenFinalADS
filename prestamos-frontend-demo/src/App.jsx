import { createBrowserRouter, RouterProvider, Navigate } from "react-router-dom";
import { ThemeProvider } from "@/contexts/theme-context";
import { ToastProvider } from "@/contexts/ToastContext";
import { FideicomisoProvider } from "@/contexts/FideicomisoContext";

// Layout & Core
import Layout from "@/routes/layout";
import PrivateRoute from "@/components/PrivateRoute";
import RoleRoute from "@/components/RoleRoute";
import Unauthorized from "@/routes/pages/auth/pages/Unauthorized";
import { AuthProvider } from "@/contexts/AuthContext";

// Auth
import LoginPage from "@/routes/pages/auth/pages/Login";
import RegisterPage from "@/routes/pages/auth/pages/RegisterPage";

// Dashboard
import DashboardPage from "@/routes/pages/dashboard/page";

// Clientes
import {
    ClientesPage,
    CreateClientPage,
    EditClientePage,
    DetailClientPage,
    ImportClientPage,
} from "@/routes/pages/clientes";

// Fideicomisos
import {
    FideicomisosPage,
    FideicomisoCreatePage,
    FideicomisoEditPage,
    FideicomisoDetailPage,
    SeleccionarFideicomisoPage,
} from "@/routes/pages/fideicomisos";

// Empresas
import {
    EmpresaPage,
    CreateEmpresaPage,
    EditEmpresaPage,
} from "@/routes/pages/empresas";

// Actividad
import {
    ActividadPage,
    ActividadCreatePage,
    ActividadEditPage,
} from "@/routes/pages/actividad";

// Prestamos
import {
    PrestamoPage,
    CreatePrestamoPage,
    EditPrestamoPage,
    PrestamoDetailPage,
    ImportarPrestamos,
    ImportCuotasPage,
} from "@/routes/pages/prestamos";

// Pagos
import {
    PagosPage,
    PagoEditPage,
} from "@/routes/pages/pagos";

// Identificaciones
import {
    TipoIdentificacionPage,
    TipoIdentificacionForm,
    EditTipoIdentificacionPage,
} from "@/routes/pages/identificaciones";




// Usuarios
import {
    UsersPage,
    EditUsuarioPage,
} from "@/routes/pages/usuarios";





const router = createBrowserRouter([
    { path: "/login", element: <LoginPage /> },
    {
        path: "/seleccionar-fideicomiso",
        element: (
            <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                <SeleccionarFideicomisoPage />
            </RoleRoute>

        ),

    },
    {
        path: "/",
        element: (
            <PrivateRoute>
                <Layout />
            </PrivateRoute>
        ),
        children: [
            { index: true, element: <DashboardPage /> },

            // Usuarios
            {
                path: "usuarios",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <UsersPage />
                    </RoleRoute>
                ),
            },
            {
                path: "usuarios/create",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <RegisterPage />
                    </RoleRoute>
                ),
            },
            {
                path: "usuarios/edit/:id",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <EditUsuarioPage />
                    </RoleRoute>
                ),
            },

            // Clientes
            {
                path: "clientes",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <ClientesPage />
                    </RoleRoute>
                ),
            },
            {
                path: "clientes/create",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <CreateClientPage />
                    </RoleRoute>
                ),
            },
            {
                path: "clientes/edit/:id",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <EditClientePage />
                    </RoleRoute>
                ),
            },
            {
                path: "clientes/detail/:id",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <DetailClientPage />
                    </RoleRoute>
                ),
            },
          
            {
                path: "clientes/importar",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <ImportClientPage />
                    </RoleRoute>
                ),
            },

            // Fideicomisos
            {
                path: "fideicomisos",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <FideicomisosPage />
                    </RoleRoute>
                ),

            },

            {
                path: "fideicomisos/create",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <FideicomisoCreatePage />
                    </RoleRoute>
                ),
            },
            {
                path: "fideicomisos/edit/:id",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <FideicomisoEditPage />
                    </RoleRoute>
                ),
            },
            {
                path: "fideicomisos/:id",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <FideicomisoDetailPage />
                    </RoleRoute>
                ),
            },

            // Tipo de Identificación
            {
                path: "identification",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <TipoIdentificacionPage />
                    </RoleRoute>
                ),
            },
            {
                path: "identification/create",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <TipoIdentificacionForm />
                    </RoleRoute>
                ),
            },
            {
                path: "identification/edit/:id",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <EditTipoIdentificacionPage />
                    </RoleRoute>
                ),
            },

            // Empresas
            {
                path: "empresas",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <EmpresaPage />
                    </RoleRoute>
                ),
            },
            {
                path: "empresas/create",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <CreateEmpresaPage />
                    </RoleRoute>
                ),
            },
            {
                path: "empresas/edit/:id",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <EditEmpresaPage />
                    </RoleRoute>
                ),
            },

            // Actividad Economica
            {
                path: "actividad",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <ActividadPage />
                    </RoleRoute>
                ),
            },
            {
                path: "actividad/create",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <ActividadCreatePage />
                    </RoleRoute>
                ),
            },
            {
                path: "actividad/edit/:id",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <ActividadEditPage />
                    </RoleRoute>
                ),
            },

            // Préstamos
            {
                path: "prestamos",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "viewer", "contador"]}>
                        <PrestamoPage />
                    </RoleRoute>
                ),
            },
            {
                path: "prestamos/create",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <CreatePrestamoPage />
                    </RoleRoute>
                ),
            },
            {
                path: "prestamos/edit/:id",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <EditPrestamoPage />
                    </RoleRoute>
                ),
            },
            {
                path: "prestamos/detail/:id",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "viewer", "contador"]}>
                        <PrestamoDetailPage />
                    </RoleRoute>
                ),
            },
            {
                path: "prestamos/importar-prestamos",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <ImportarPrestamos />
                    </RoleRoute>
                ),
            },
            {
                path: "prestamos/importar-cuotas",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <ImportCuotasPage />
                    </RoleRoute>
                ),
            },
           
            // Pagos
            {
                path: "pagos",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <PagosPage />
                    </RoleRoute>
                ),
            },
            {
                path: "pagos/edit/:id",
                element: (
                    <RoleRoute allowedRoles={["admin", "negocios", "contador", "viewer"]}>
                        <PagoEditPage />
                    </RoleRoute>
                ),
            },
         
          
         


            




            { path: "unauthorized", element: <Unauthorized /> },
        ],
    },
]);

function App() {
    return (
        <AuthProvider>
            <FideicomisoProvider>
                <ThemeProvider storageKey="theme">
                    <ToastProvider>
                        <RouterProvider router={router} />
                    </ToastProvider>
                </ThemeProvider>
            </FideicomisoProvider>
        </AuthProvider>
    );
}

export default App;
