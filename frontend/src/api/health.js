import api from './index'

export const getHealthRecords = (params) => api.get('/health-records', { params })
export const createHealthRecord = (data) => api.post('/health-records', data)
export const createHealthRecordsBatch = (records) => api.post('/health-records/batch', { records })
export const deleteHealthRecord = (id) => api.delete(`/health-records/${id}`)
export const getTrends = (params) => api.get('/health-records/trends', { params })
export const getCategories = () => api.get('/meta/categories')
export const getMetrics = (categoryId) => api.get(`/meta/categories/${categoryId}/metrics`)
export const getAllMetrics = () => api.get('/meta/metrics')
