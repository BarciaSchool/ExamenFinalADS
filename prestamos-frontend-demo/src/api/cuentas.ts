import api from "./axios";
const prefix = "prestamo/api/";
export function importCuotas(formData) {
    return api.post(
        `${prefix}importar-cuotas/`,
        formData,
        {
            headers: { "Content-Type": "multipart/form-data" },
        }
    );
}
