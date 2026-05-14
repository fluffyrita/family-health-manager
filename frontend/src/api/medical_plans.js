import api from './index'

export const getMedicalPlans = (params) => api.get('/medical-plans', { params })
export const createMedicalPlan = (data) => api.post('/medical-plans', data)
export const updateMedicalPlan = (id, data) => api.put(`/medical-plans/${id}`, data)
export const deleteMedicalPlan = (id) => api.delete(`/medical-plans/${id}`)
