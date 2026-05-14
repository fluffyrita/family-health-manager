import api from './index'

export const getMedicalVisits = (params) => api.get('/medical-visits', { params })
export const createMedicalVisit = (data) => api.post('/medical-visits', data)
export const updateMedicalVisit = (id, data) => api.put(`/medical-visits/${id}`, data)
export const deleteMedicalVisit = (id) => api.delete(`/medical-visits/${id}`)
