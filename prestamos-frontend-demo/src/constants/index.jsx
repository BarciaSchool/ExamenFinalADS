import {
  Home,
  Landmark,
  Users,
  Wallet,
  CreditCard,
  IdCard,
  Building2,
  Pickaxe,
  Settings,
  Notebook,
} from "lucide-react";
import ProfileImage from "@/assets/profile-image.jpg";
import ProductImage from "@/assets/product-image.jpg";
export const ALL_ROLES = ["admin", "contador", "negocios", "viewer"];
export const ADMIN = ["admin"];
export const NEGOCIOS = ["admin", "negocios"];
export const VIEWER = ["viewer", "admin", "negocios", "contador"];
export const navbarLinks = [
  {
    title: "Dashboard",
    links: [
      {
        label: "Dashboard",
        icon: Home,
        path: "/",
        roles: ALL_ROLES,
      },
    ],
  },
  {
    title: "Fideicomisos",
    links: [
      {
        label: "Fideicomisos",
        icon: Landmark,
        path: "/fideicomisos",
        roles: ALL_ROLES,
      },
    ],
  },
  {
    title: "Clientes",
    links: [
      {
        label: "Clientes",
        icon: Users,
        path: "/clientes",
        roles: ALL_ROLES,
      },
    ],
  },
  {
    title: "Préstamos",
    links: [
      {
        label: "Préstamos",
        icon: CreditCard,
        path: "/prestamos",
        roles: ALL_ROLES,
      },
    ],
  },
  {
    title: "Pagos",
    links: [
      {
        label: "Listado",
        icon: Wallet,
        path: "/pagos",
        roles: ALL_ROLES,
      },
    ],
  },
  {
    title: "Tipos de Identificación",
    links: [
      {
        label: "Listado",
        icon: IdCard,
        path: "/identification",
        roles: ALL_ROLES,
      },
    ],
  },
  {
    title: "Empresas",
    links: [
      {
        label: "Listado",
        icon: Building2,
        path: "/empresas",
        roles: ALL_ROLES,
      },
    ],
  },
  {
    title: "Actividad Económica",
    links: [
      {
        label: "Listado",
        icon: Pickaxe,
        path: "/actividad",
        roles: ALL_ROLES,
      },
    ],
  },


  {
    title: "Administración",
    links: [
      {
        label: "Usuarios",
        icon: Users,
        path: "/usuarios",
        roles: ALL_ROLES,
      },
    ],
  },
];


export const estadosPrestamo = [
  { value: "ACT", label: "Activo" },
  { value: "PAG", label: "Pagado" },
];

export const tipoTabla = [
  { value: "F", label: "FRANCESA" },

];

export const tipoPago = [
  { value: "NORMAL", label: "Normal" },
];


