import api from './axios';


export const getSwaggerApiDoc = () => {

    return api.get('/swagger');
}

export const getRedocApiDoc = () => {
    return api.get('/redoc');
}

export const getSwaggerJsonApiDoc = () => {
    return api.get('/swagger.json');
}