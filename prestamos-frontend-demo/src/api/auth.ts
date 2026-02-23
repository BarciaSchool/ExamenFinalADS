import api from './axios';

/**
 * Obtiene el listado de cargos
 * @returns Promise con data: Cargo[]
 */
export function getCargos() {
    return api.get('/cargos/');
}

/**
 * Obtiene el listado de departamentos
 * @returns Promise con data: Departamento[]
 */
export function getDepartamentos() {
    return api.get('/departamentos/');
}