import api from "./axios"; 
const prefix = "pagos/api";
export const getPagos = (params?: any) => {
  return api.get(`${prefix}/pagos/`, { params });
};

export const getPagoById = (id: number) => {
  return api.get(`${prefix}/pagos/${id}/`);
};

export const updatePago = (id: number, data: { descripcion: string }) => {
  return api.patch(`${prefix}/pagos/${id}/`, data);
};

export const importPagos = (archivoCsv: File) => {
    const formData = new FormData();
    formData.append('archivo_csv', archivoCsv);
  
    return api.post(`${prefix}/import/`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  };

  export const importPagosNoValidate = (archivoCsv: File) => {
    const formData = new FormData();
    formData.append('archivo_csv', archivoCsv);

    return api.post(`${prefix}/import/no-validate/`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  };


  