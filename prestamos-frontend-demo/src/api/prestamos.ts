import api from "./axios";
const prefix = "prestamo/api/";

export const getPrestamos = (params) => api.get(`${prefix}prestamos/`, { params });
export const getPrestamosNoPaginated = (params) => api.get(`${prefix}prestamos/sin-paginacion`, { params });

export const getPrestamosCab = (params) => api.get(`${prefix}prestamos-cab/`, { params });
export const getPrestamosCabNoPaginated = (params) => api.get(`${prefix}prestamos-cab/sin-paginacion`, { params });


export const getPrestamoById = (id: number) => api.get(`${prefix}prestamos/${id}/`);
export const createPrestamo = (data: any) => api.post(`${prefix}prestamos/`, data);
export const updatePrestamo = (id: number, data: any) => api.put(`${prefix}prestamos/${id}/`, data);
export const deletePrestamo = (id: number) => api.delete(`${prefix}prestamos/${id}/`);
export const importPrestamos = (formData: FormData) =>
  api.post(`${prefix}importar-prestamos/`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
  });


export const getValoresPago = (prestamoId, cuotaId, fecha) => {
    return api.post(`${prefix}api/valor/${prestamoId}/${cuotaId}/`, { fecha });
};

export const registrarPago = (prestamoId: number, cuotaId: number, data: any) => {
    return api.post(`pagos/${prestamoId}/${cuotaId}/registrar_pago/`, data);
  };

export const getRecomendacionPago = (prestamoId: number, cuotaId: number, fecha: string) =>
    api.post(`${prefix}valor/${prestamoId}/${cuotaId}/`, { fecha });

