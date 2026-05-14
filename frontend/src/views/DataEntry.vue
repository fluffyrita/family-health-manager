<template>
  <div>
    <div class="page-header">
      <h2>健康数据录入</h2>
      <p>手动录入检查数据</p>
    </div>

    <el-card>
      <el-form :model="form" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="家庭成员" required>
              <el-select v-model="form.member_id" placeholder="选择成员">
                <el-option v-for="m in members" :key="m.id" :label="m.name" :value="m.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="检查日期" required>
              <el-date-picker v-model="form.recorded_at" type="date" value-format="YYYY-MM-DD" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="检查类别" required>
          <el-select v-model="selectedCategory" placeholder="选择类别" @change="loadMetrics">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>

        <div v-if="metrics.length" class="metrics-grid">
          <div v-for="metric in metrics" :key="metric.id" class="metric-item">
            <label>{{ metric.name }} <span class="unit">({{ metric.unit }})</span></label>
            <el-input
              v-model="metricValues[metric.id]"
              :placeholder="getRefText(metric)"
              size="small"
            />
          </div>
        </div>

        <el-form-item label="备注">
          <el-input v-model="form.notes" type="textarea" :rows="2" />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="submitting">保存数据</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getMembers } from '../api/members'
import { getCategories, getMetrics, createHealthRecordsBatch } from '../api/health'

const members = ref([])
const categories = ref([])
const metrics = ref([])
const metricValues = ref({})
const selectedCategory = ref(null)
const submitting = ref(false)

const form = ref({
  member_id: null,
  recorded_at: new Date().toISOString().slice(0, 10),
  notes: '',
})

const getRefText = (metric) => {
  if (metric.reference_text) return metric.reference_text
  if (metric.reference_low != null && metric.reference_high != null) {
    return `${metric.reference_low}-${metric.reference_high}`
  }
  return ''
}

const loadMetrics = async (categoryId) => {
  const { data } = await getMetrics(categoryId)
  metrics.value = data
  metricValues.value = {}
}

const handleSubmit = async () => {
  if (!form.value.member_id || !form.value.recorded_at) {
    ElMessage.warning('请选择成员和日期')
    return
  }
  const records = []
  for (const [metricId, value] of Object.entries(metricValues.value)) {
    if (value === '' || value == null) continue
    const numValue = parseFloat(value)
    records.push({
      member_id: form.value.member_id,
      metric_id: parseInt(metricId),
      value_numeric: isNaN(numValue) ? null : numValue,
      value_text: isNaN(numValue) ? value : null,
      recorded_at: form.value.recorded_at,
      source: 'manual',
      notes: form.value.notes || null,
    })
  }
  if (!records.length) {
    ElMessage.warning('请至少填写一项指标数据')
    return
  }
  submitting.value = true
  try {
    await createHealthRecordsBatch(records)
    ElMessage.success(`成功保存 ${records.length} 条记录`)
    metricValues.value = {}
  } catch (e) {
    ElMessage.error('保存失败')
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  const [membersRes, categoriesRes] = await Promise.all([getMembers(), getCategories()])
  members.value = membersRes.data
  categories.value = categoriesRes.data
})
</script>

<style scoped>
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin: 16px 0 24px;
  padding: 16px;
  background: #fafafa;
  border-radius: 8px;
}
.metric-item label {
  display: block;
  font-size: 13px;
  margin-bottom: 4px;
  color: #606266;
}
.unit {
  color: #909399;
  font-size: 11px;
}
</style>
