import api from './index'

export const uploadReport = (formData) => api.post('/ocr/upload', formData, {
  headers: { 'Content-Type': 'multipart/form-data' },
  timeout: 60000,
})

export const confirmReport = (reportId, data) => api.put(`/ocr/reports/${reportId}/confirm`, data)
export const getReports = (params) => api.get('/ocr/reports', { params })
