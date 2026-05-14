import api from './index'

export const getMedications = (params) => api.get('/medications', { params })
export const createMedication = (data) => api.post('/medications', data)
export const updateMedication = (id, data) => api.put(`/medications/${id}`, data)
export const deleteMedication = (id) => api.delete(`/medications/${id}`)
