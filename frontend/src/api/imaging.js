import api from './index'

export const getImagingReports = (memberId) => api.get(`/members/${memberId}/imaging-reports`)
export const createImagingReport = (memberId, data) => api.post(`/members/${memberId}/imaging-reports`, data)
export const updateImagingReport = (reportId, data) => api.put(`/members/imaging-reports/${reportId}`, data)
export const deleteImagingReport = (reportId) => api.delete(`/members/imaging-reports/${reportId}`)
