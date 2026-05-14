<template>
  <div v-if="member" class="health-report">
    <div class="page-header">
      <h2>{{ member.name }} 的健康档案</h2>
      <el-button type="success" @click="exportPdf" style="margin-left: auto;">导出PDF</el-button>
    </div>

    <!-- 一、基本信息 -->
    <el-card class="section-card">
      <template #header>
        <div class="section-header">
          <span class="section-title">一、基本信息</span>
          <el-button text type="primary" @click="showEditInfo = true">编辑</el-button>
        </div>
      </template>
      <el-descriptions :column="4" border>
        <el-descriptions-item label="姓名">{{ member.name }}</el-descriptions-item>
        <el-descriptions-item label="性别">{{ member.gender === 'male' ? '男' : member.gender === 'female' ? '女' : '未填写' }}</el-descriptions-item>
        <el-descriptions-item label="出生年月">
          {{ member.birth_date || '未填写' }}
          <span v-if="age !== null" class="age-text">（{{ age }}岁）</span>
        </el-descriptions-item>
        <el-descriptions-item label="血型">{{ member.blood_type || '未填写' }}</el-descriptions-item>
        <el-descriptions-item label="身高">{{ member.height ? `${member.height}cm` : '未填写' }}</el-descriptions-item>
        <el-descriptions-item label="体重">{{ member.weight ? `${member.weight}kg` : '未填写' }}</el-descriptions-item>
        <el-descriptions-item label="BMI">
          <template v-if="bmi !== null">
            {{ bmi }} <el-tag :type="bmiTagType" size="small">{{ bmiLabel }}</el-tag>
          </template>
          <span v-else class="text-muted">未填写</span>
        </el-descriptions-item>
        <el-descriptions-item label="过敏史">{{ member.allergies || '暂无' }}</el-descriptions-item>
      </el-descriptions>
      <div class="info-blocks" v-if="member.health_summary || member.lifestyle_habits || member.family_history">
        <div class="info-block" v-if="member.health_summary">
          <label>健康摘要</label>
          <p>{{ member.health_summary }}</p>
        </div>
        <div class="info-block" v-if="member.lifestyle_habits">
          <label>生活习惯</label>
          <p>{{ member.lifestyle_habits }}</p>
        </div>
        <div class="info-block" v-if="member.family_history">
          <label>家族病史</label>
          <p>{{ member.family_history }}</p>
        </div>
      </div>
      <div v-else class="info-empty">
        <el-text type="info">点击"编辑"补充健康摘要、生活习惯、家族病史等信息</el-text>
      </div>
    </el-card>

    <!-- 二、既往就诊 -->
    <el-card class="section-card">
      <template #header>
        <div class="section-header">
          <span class="section-title">二、既往就诊</span>
          <el-button text type="primary" @click="showAddVisit = true">添加就诊</el-button>
        </div>
      </template>
      <el-table :data="visits" stripe empty-text="暂无就诊记录" size="default">
        <el-table-column prop="visit_date" label="时间" width="110" />
        <el-table-column prop="department" label="科室" width="100" />
        <el-table-column label="主要检查结果">
          <template #default="{ row }">
            <span>{{ row.diagnosis || '' }}</span>
            <span v-if="row.prescription" class="text-muted"> | {{ row.prescription }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button text size="small" type="danger" @click="deleteVisit(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 三、主要健康指标情况 -->
    <el-card class="section-card" v-if="metricsGroups.length">
      <template #header>
        <span class="section-title">三、主要指标</span>
      </template>
      <div v-for="group in metricsGroups" :key="group.name" class="metric-group">
        <div class="metric-group-header">
          <h4>{{ group.name }}</h4>
        </div>
        <el-table v-if="group.metrics.length" :data="group.metrics" stripe size="small" class="metric-table">
          <el-table-column label="指标" width="160">
            <template #default="{ row }">
              {{ row.metric_name }}<span v-if="row.unit" class="unit-text"> ({{ row.unit }})</span>
            </template>
          </el-table-column>
          <el-table-column label="参考范围" width="110">
            <template #default="{ row }">
              <span class="ref-range">{{ row.reference_range || '-' }}</span>
            </template>
          </el-table-column>
          <el-table-column v-for="(date, idx) in group.dates" :key="idx" :label="date" min-width="120">
            <template #default="{ row }">
              <template v-if="row.values[idx]">
                <span :class="{ abnormal: row.values[idx].is_abnormal }">
                  {{ row.values[idx].value }}
                </span>
                <el-tag v-if="row.values[idx].is_abnormal" type="danger" size="small" class="status-tag">
                  {{ row.values[idx].abnormal_direction === 'high' ? '↑' : '↓' }}
                </el-tag>
              </template>
              <span v-else class="no-data">-</span>
            </template>
          </el-table-column>
        </el-table>
        <div v-else class="group-empty">
          <el-text type="info" size="small">暂无记录</el-text>
        </div>
      </div>
    </el-card>

    <!-- 四、影像检查 -->
    <el-card class="section-card">
      <template #header>
        <div class="section-header">
          <span class="section-title">四、影像检查</span>
          <el-button text type="primary" @click="openAddImaging">添加检查</el-button>
        </div>
      </template>
      <template v-if="imagingMetricGroups.length || imagingReports.length">
        <!-- 描述性影像报告（如超声、CT） -->
        <div v-for="(report, idx) in imagingReports" :key="report.id" class="imaging-report">
          <div class="imaging-report-header">
            <span class="imaging-report-title">{{ idx + 1 }}. {{ report.exam_type }}</span>
            <span class="imaging-report-date">{{ report.exam_date }}</span>
            <span v-if="report.hospital" class="imaging-report-hospital">{{ report.hospital }}</span>
            <el-button text size="small" type="danger" style="margin-left: auto;" @click="deleteImagingReport(report)">删除</el-button>
          </div>
          <el-descriptions :column="1" border size="small" class="imaging-findings">
            <el-descriptions-item v-for="f in report.findings" :key="f.organ" :label="f.organ">
              {{ f.description }}
            </el-descriptions-item>
            <el-descriptions-item label="结论" v-if="report.conclusion">
              <span class="imaging-conclusion">{{ report.conclusion }}</span>
            </el-descriptions-item>
          </el-descriptions>
        </div>
        <!-- 数值型影像指标（如 FibroScan），支持时间对比 -->
        <div v-for="(group, gidx) in imagingMetricGroups" :key="group.name" class="metric-group">
          <div class="metric-group-header">
            <h4>{{ imagingReports.length + gidx + 1 }}. {{ group.name.replace(/^\d+\.\s*/, '') }}</h4>
          </div>
          <el-table v-if="group.metrics.length" :data="group.metrics" stripe size="small" class="metric-table">
            <el-table-column label="指标" width="160">
              <template #default="{ row }">
                {{ row.metric_name }}<span v-if="row.unit" class="unit-text"> ({{ row.unit }})</span>
              </template>
            </el-table-column>
            <el-table-column label="参考范围" width="110">
              <template #default="{ row }">
                <span class="ref-range">{{ row.reference_range || '-' }}</span>
              </template>
            </el-table-column>
            <el-table-column v-for="(date, didx) in group.dates" :key="didx" :label="date" min-width="120">
              <template #default="{ row }">
                <template v-if="row.values[didx]">
                  <span :class="{ abnormal: row.values[didx].is_abnormal }">
                    {{ row.values[didx].value }}
                  </span>
                  <el-tag v-if="row.values[didx].is_abnormal" type="danger" size="small" class="status-tag">
                    {{ row.values[didx].abnormal_direction === 'high' ? '↑' : '↓' }}
                  </el-tag>
                </template>
                <span v-else class="no-data">-</span>
              </template>
            </el-table-column>
          </el-table>
          <div v-else class="group-empty">
            <el-text type="info" size="small">暂无记录</el-text>
          </div>
        </div>
      </template>
      <div v-else class="info-empty">
        <el-text type="info">暂无影像检查记录</el-text>
      </div>
    </el-card>

    <!-- 编辑基本信息弹窗 -->
    <el-dialog v-model="showEditInfo" title="编辑基本信息" width="600px">
      <el-form :model="editForm" label-width="80px">
        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="姓名">
              <el-input v-model="editForm.name" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="性别">
              <el-select v-model="editForm.gender" placeholder="选择性别">
                <el-option label="男" value="male" />
                <el-option label="女" value="female" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="出生年月">
              <el-date-picker v-model="editForm.birth_date" type="date" value-format="YYYY-MM-DD" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="身高(cm)">
              <el-input-number v-model="editForm.height" :min="0" :max="250" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="体重(kg)">
              <el-input-number v-model="editForm.weight" :min="0" :max="200" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="血型">
              <el-select v-model="editForm.blood_type" placeholder="选择血型" clearable>
                <el-option label="A型" value="A" />
                <el-option label="B型" value="B" />
                <el-option label="AB型" value="AB" />
                <el-option label="O型" value="O" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="过敏史">
          <el-input v-model="editForm.allergies" placeholder="如：青霉素过敏" />
        </el-form-item>
        <el-form-item label="健康摘要">
          <el-input v-model="editForm.health_summary" type="textarea" :rows="3" placeholder="关键健康状况总结" />
        </el-form-item>
        <el-form-item label="生活习惯">
          <el-input v-model="editForm.lifestyle_habits" type="textarea" :rows="2" placeholder="烟酒、运动、睡眠等" />
        </el-form-item>
        <el-form-item label="家族病史">
          <el-input v-model="editForm.family_history" type="textarea" :rows="2" placeholder="家族遗传或高发疾病" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditInfo = false">取消</el-button>
        <el-button type="primary" @click="saveInfo">保存</el-button>
      </template>
    </el-dialog>

    <!-- 添加就诊弹窗 -->
    <el-dialog v-model="showAddVisit" title="添加就诊记录" width="500px">
      <el-form :model="visitForm" label-width="80px">
        <el-form-item label="就诊日期" required>
          <el-date-picker v-model="visitForm.visit_date" type="date" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="科室">
          <el-input v-model="visitForm.department" placeholder="如：内分泌科" />
        </el-form-item>
        <el-form-item label="医院">
          <el-input v-model="visitForm.hospital" />
        </el-form-item>
        <el-form-item label="检查结果">
          <el-input v-model="visitForm.diagnosis" type="textarea" :rows="3" placeholder="主要检查结果" />
        </el-form-item>
        <el-form-item label="处方/医嘱">
          <el-input v-model="visitForm.prescription" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddVisit = false">取消</el-button>
        <el-button type="primary" @click="saveVisit">保存</el-button>
      </template>
    </el-dialog>

    <!-- 添加影像检查弹窗 -->
    <el-dialog v-model="showAddImaging" title="添加影像检查" width="600px">
      <el-form :model="imagingForm" label-width="80px">
        <el-row :gutter="16">
          <el-col :span="8">
            <el-form-item label="检查类型">
              <el-input v-model="imagingForm.exam_type" placeholder="如：肝胆脾超声" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="检查日期" required>
              <el-date-picker v-model="imagingForm.exam_date" type="date" value-format="YYYY-MM-DD" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="医院">
              <el-input v-model="imagingForm.hospital" />
            </el-form-item>
          </el-col>
        </el-row>
        <div class="finding-rows">
          <div v-for="(f, idx) in imagingForm.findings" :key="idx" class="finding-row">
            <el-input v-model="f.organ" placeholder="器官/部位" style="width: 120px;" />
            <el-input v-model="f.description" placeholder="检查所见" style="flex: 1;" />
            <el-button text type="danger" @click="imagingForm.findings.splice(idx, 1)" :disabled="imagingForm.findings.length <= 1">删除</el-button>
          </div>
          <el-button text type="primary" @click="imagingForm.findings.push({ organ: '', description: '' })">+ 添加器官</el-button>
        </div>
        <el-form-item label="结论">
          <el-input v-model="imagingForm.conclusion" type="textarea" :rows="2" placeholder="检查结论" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddImaging = false">取消</el-button>
        <el-button type="primary" @click="saveImagingReport">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getMember, updateMember } from '../api/members'
import { getMedicalVisits, createMedicalVisit, deleteMedicalVisit } from '../api/medical_visits'
import { getGroupedRecords } from '../api/member_metric_groups'
import { getImagingReports, createImagingReport, deleteImagingReport as deleteImagingReportApi } from '../api/imaging'

const route = useRoute()
const member = ref(null)
const visits = ref([])
const metricGroups = ref([])
const imagingReports = ref([])

const metricsGroups = computed(() => metricGroups.value.filter(g => g.section !== 'imaging'))
const imagingMetricGroups = computed(() => metricGroups.value.filter(g => g.section === 'imaging'))

const showEditInfo = ref(false)
const showAddVisit = ref(false)
const showAddImaging = ref(false)
const editForm = ref({})
const visitForm = ref({ visit_date: null, department: '', hospital: '', diagnosis: '', prescription: '' })
const imagingForm = ref({ exam_type: '', exam_date: null, hospital: '', findings: [{ organ: '', description: '' }], conclusion: '' })

const age = computed(() => {
  if (!member.value?.birth_date) return null
  const today = new Date()
  const birth = new Date(member.value.birth_date)
  let a = today.getFullYear() - birth.getFullYear()
  const monthDiff = today.getMonth() - birth.getMonth()
  if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birth.getDate())) {
    a--
  }
  return a >= 0 ? a : null
})

const bmi = computed(() => {
  const h = member.value?.height
  const w = member.value?.weight
  if (!h || !w || h <= 0) return null
  return (w / ((h / 100) ** 2)).toFixed(1)
})

const bmiLabel = computed(() => {
  const v = parseFloat(bmi.value)
  if (v < 18.5) return '偏瘦'
  if (v < 24) return '正常'
  if (v < 28) return '偏胖'
  return '肥胖'
})

const bmiTagType = computed(() => {
  const v = parseFloat(bmi.value)
  if (v < 18.5) return 'warning'
  if (v < 24) return 'success'
  if (v < 28) return 'warning'
  return 'danger'
})

const loadData = async () => {
  const memberId = route.params.id
  const { data: m } = await getMember(memberId)
  member.value = m
  const { data: v } = await getMedicalVisits({ member_id: memberId })
  visits.value = v
  const { data: gr } = await getGroupedRecords(memberId)
  metricGroups.value = gr
  const { data: ir } = await getImagingReports(memberId)
  imagingReports.value = ir
}

const saveInfo = async () => {
  await updateMember(member.value.id, editForm.value)
  ElMessage.success('已保存')
  showEditInfo.value = false
  await loadData()
}

const saveVisit = async () => {
  if (!visitForm.value.visit_date) {
    ElMessage.warning('请选择日期')
    return
  }
  await createMedicalVisit({ ...visitForm.value, member_id: member.value.id })
  ElMessage.success('已添加')
  showAddVisit.value = false
  visitForm.value = { visit_date: null, department: '', hospital: '', diagnosis: '', prescription: '' }
  await loadData()
}

const deleteVisit = async (row) => {
  await deleteMedicalVisit(row.id)
  ElMessage.success('已删除')
  await loadData()
}

const openAddImaging = () => {
  imagingForm.value = { exam_type: '', exam_date: null, hospital: '', findings: [{ organ: '', description: '' }], conclusion: '' }
  showAddImaging.value = true
}

const saveImagingReport = async () => {
  if (!imagingForm.value.exam_type || !imagingForm.value.exam_date) {
    ElMessage.warning('请填写检查类型和日期')
    return
  }
  const findings = imagingForm.value.findings.filter(f => f.organ || f.description)
  await createImagingReport(member.value.id, {
    exam_type: imagingForm.value.exam_type,
    exam_date: imagingForm.value.exam_date,
    hospital: imagingForm.value.hospital || null,
    findings,
    conclusion: imagingForm.value.conclusion || null,
  })
  ElMessage.success('已添加')
  showAddImaging.value = false
  await loadData()
}

const deleteImagingReport = async (report) => {
  await deleteImagingReportApi(report.id)
  ElMessage.success('已删除')
  await loadData()
}

const exportPdf = () => {
  window.open(`/api/members/${route.params.id}/export-pdf`, '_blank')
}

onMounted(() => {
  loadData()
})

watch(() => route.params.id, () => {
  loadData()
})

watch(showEditInfo, (val) => {
  if (val && member.value) {
    editForm.value = {
      name: member.value.name,
      gender: member.value.gender,
      birth_date: member.value.birth_date,
      height: member.value.height,
      weight: member.value.weight,
      blood_type: member.value.blood_type,
      allergies: member.value.allergies,
      health_summary: member.value.health_summary,
      lifestyle_habits: member.value.lifestyle_habits,
      family_history: member.value.family_history,
    }
  }
})
</script>

<style scoped>
.health-report {
  max-width: 900px;
}
.page-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
}
.section-card {
  margin-bottom: 24px;
}
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.section-title {
  font-size: 15px;
  font-weight: 600;
  color: #1d4ed8;
}
.info-blocks {
  margin-top: 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.info-block {
  padding: 10px 14px;
  background: #f8fafc;
  border-radius: 6px;
  border-left: 3px solid #e2e8f0;
}
.info-block label {
  font-size: 13px;
  font-weight: 600;
  color: #64748b;
}
.info-block p {
  margin: 4px 0 0;
  font-size: 14px;
  color: #334155;
  white-space: pre-line;
  line-height: 1.6;
}
.info-empty {
  margin-top: 16px;
  text-align: center;
  padding: 12px;
}
.text-muted {
  color: #909399;
}
.age-text {
  font-size: 13px;
  color: #909399;
}
.abnormal {
  color: #f56c6c;
  font-weight: 600;
}
.metric-group {
  margin-bottom: 24px;
  padding-bottom: 20px;
  border-bottom: 1px solid #f0f0f0;
}
.metric-group:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}
.metric-group-header {
  display: flex;
  align-items: baseline;
  gap: 12px;
  margin-bottom: 10px;
}
.metric-group-header h4 {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}
.group-desc {
  font-size: 12px;
  color: #909399;
}
.metric-table {
  margin-top: 4px;
}
.status-tag {
  margin-left: 4px;
}
.unit-text {
  font-size: 12px;
  color: #909399;
}
.ref-range {
  font-size: 12px;
  color: #909399;
}
.no-data {
  color: #c0c4cc;
}
.group-empty {
  padding: 8px 0;
}
.imaging-report {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #f0f0f0;
}
.imaging-report:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}
.imaging-report-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 10px;
}
.imaging-report-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}
.imaging-report-date {
  font-size: 13px;
  color: #606266;
}
.imaging-report-hospital {
  font-size: 12px;
  color: #909399;
}
.imaging-conclusion {
  font-weight: 600;
  color: #1d4ed8;
}
.finding-rows {
  margin-bottom: 16px;
}
.finding-row {
  display: flex;
  gap: 8px;
  align-items: center;
  margin-bottom: 8px;
}
</style>
