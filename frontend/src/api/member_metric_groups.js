import api from './index'

export const getGroupedRecords = (memberId) => api.get(`/members/${memberId}/grouped-records`)
export const getMetricGroups = (memberId) => api.get(`/members/${memberId}/metric-groups`)
