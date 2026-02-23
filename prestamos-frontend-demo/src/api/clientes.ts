import api from "./axios";
const prefix = "client/api/";

export const getClientes = (params) => api.get(`${prefix}clientes/`, { params });
export const getAllClientes = (params) => api.get(`${prefix}clientes/all`, { params });

export const getClienteById = (id: number) => api.get(`${prefix}clientes/${id}/`);
export const createCliente = (data: any) => api.post(`${prefix}clientes/`, data);
export const updateCliente = (id: number, data: any) => api.put(`${prefix}clientes/${id}/`, data);
export const deleteCliente = (id: number) => api.delete(`${prefix}clientes/${id}/`);

export const getTiposIdentificacion = (params) =>
    api.get(`${prefix}tipo-identificacion/`, { params });
export const getTiposIdentificacionById = (id: number) => api.get(`${prefix}tipo-identificacion/${id}/`);
export const createTiposIdentificacion = (data: any) => api.post(`${prefix}tipo-identificacion/`, data);
export const updateTiposIdentificacion = (id: number, data: any) => api.put(`${prefix}tipo-identificacion/${id}/`, data);
export const deleteTiposIdentificacion = (id: number) => api.delete(`${prefix}tipo-identificacion/${id}/`);


export const getEmpresas = (params) =>
    api.get(`${prefix}empresas/`, { params });
export const getEmpresaById = (id: number) => api.get(`${prefix}empresas/${id}/`);
export const createEmpresas = (data: any) => api.post(`${prefix}empresas/`, data);
export const updateEmpresas = (id: number, data: any) => api.put(`${prefix}empresas/${id}/`, data);
export const deleteEmpresas = (id: number) => api.delete(`${prefix}empresas/${id}/`);


export const getActividadesEconomicas = (params) =>
    api.get(`${prefix}actividades-economicas/`, { params });
export const getActividadesEconomicasById = (id: number) => api.get(`${prefix}actividades-economicas/${id}/`);
export const createActividadesEconomicas = (data: any) => api.post(`${prefix}actividades-economicas/`, data);
export const updateActividadesEconomicas = (id: number, data: any) => api.put(`${prefix}actividades-economicas/${id}/`, data);
export const deleteActividadesEconomicas = (id: number) => api.delete(`${prefix}actividades-economicas/${id}/`);

export const getFideicomisos = (params) => api.get(`${prefix}fideicomisos/`, { params });
export const getFideicomisosById = (id: number) => api.get(`${prefix}fideicomisos/${id}/`);
export const createFideicomisos = (data: any) => api.post(`${prefix}fideicomisos/`, data);
export const updateFideicomisos = (id: number, data: any) => api.put(`${prefix}fideicomisos/${id}/`, data);
export const deleteFideicomisos = (id: number) => api.delete(`${prefix}fideicomisos/${id}/`);

export const importClients = (formData: FormData) =>
    api.post(`${prefix}importar-clientes/`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
    });
