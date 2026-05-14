<template>
  <div>
    <div class="page-header">
      <h2>健康报告生成</h2>
      <p>为家庭成员生成健康数据报告</p>
    </div>

    <el-row :gutter="20">
      <el-col :span="8">
        <el-card>
          <template #header><span>报告配置</span></template>
          <el-form label-width="80px">
            <el-form-item label="成员">
              <el-select v-model="config.member_id">
                <el-option v-for="m in members" :key="m.id" :label="m.name" :value="m.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="时间范围">
              <el-date-picker
                v-model="config.dateRange"
                type="daterange"
                value-format="YYYY-MM-DD"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
              />
            </el-form-item>
            <el-form-item label="报告类型">
              <el-radio-group v-model="config.type">
                <el-radio value="comprehensive">综合报告</el-radio>
                <el-radio value="category">单项报告</el-radio>
              </el-radio-group>
            </el-form-item>
            <el-form-item v-if="config.type === 'category'" label="选择类别">
              <el-select v-model="config.category_id">
                <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="generateReport" :loading="generating">生成报告</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <el-col :span="16">
        <el-card v-if="report">
          <template #header>
            <div style="display:flex; justify-content:space-between; align-items:center">
              <span>{{ report.title }}</span>
            </div>
          </template>
          <div class="report-content">
            <div class="report-section" v-for="section in report.sections" :key="section.name">
              <h4>{{ section.name }}</h4>
              <el-table :data="section.records" stripe size="small">
                <el-table-column prop="metric_name" label="指标" width="140" />
                <el-table-column label="数值" width="100">
                  <template #default="{ row }">
                    <span :class="{ abnormal: row.is_abnormal }">{{ row.value_numeric ?? row.value_text }}</span>
                  </template>
                </el-table-column>
                <el-table-column prop="metric_unit" label="单位" width="80" />
                <el-table-column prop="recorded_at" label="日期" width="110" />
                <el-table-column label="状态" width="80">
                  <template #default="{ row }">
                    <el-tag v-if="row.is_abnormal" type="danger" size="small">
                      {{ row.abnormal_direction === 'high' ? '偏高' : '偏低' }}
                    </el-tag>
                    <el-tag v-else type="success" size="small">正常</el-tag>
                  </template>
                </el-table-column>
              </el-table>
            </div>
            <div v-if="report.abnormal_summary.length" class="abnormal-section">
              <h4>异常项汇总</h4>
              <el-alert
                v-for="item in report.abnormal_summary"
                :key="item.metric_name"
                :title="`${item.metric_name}: ${item.value} ${item.unit} (${item.direction === 'high' ? '偏高' : '偏低'})`"
                type="warning"
                :closable="false"
                show-icon
                style="margin-bottom: 8px"
              />
            </div>
          </div>
        </el-card>
        <el-empty v-else description="配置参数后生成报告" />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getMembers } from '../api/members'
import { getCategories, getHealthRecords } from '../api/health'

const members = ref([])
const categories = ref([])
const generating = ref(false)
const report = ref(null)

const config = ref({
  member_id: null,
  dateRange: null,
  type: 'comprehensive',
  category_id: null,
})

const generateReport = async () => {
  if (!config.value.member_id) {
    ElMessage.warning('请选择成员')
    return
  }
  generating.value = true
  try {
    const params = { member_id: config.value.member_id, limit: 500 }
    if (config.value.dateRange) {
      params.start_date = config.value.dateRange[0]
      params.end_date = config.value.dateRange[1]
    }
    if (config.value.type === 'category' && config.value.category_id) {
      params.category_id = config.value.category_id
    }
    const { data: records } = await getHealthRecords(params)

    const member = members.value.find(m => m.id === config.value.member_id)
    const grouped = {}
    for (const r of records) {
      const cat = r.category_name || '其他'
      if (!grouped[cat]) grouped[cat] = []
      grouped[cat].push(r)
    }
    const sections = Object.entries(grouped).map(([name, recs]) => ({ name, records: recs }))
    const abnormal_summary = records
      .filter(r => r.is_abnormal)
      .map(r => ({ metric_name: r.metric_name, value: r.value_numeric, unit: r.metric_unit, direction: r.abnormal_direction }))

    report.value = {
      title: `${member.name} 健康报告`,
      sections,
      abnormal_summary,
    }
  } catch (e) {
    ElMessage.error('生成失败')
  } finally {
    generating.value = false
  }
}

onMounted(async () => {
  const [membersRes, categoriesRes] = await Promise.all([getMembers(), getCategories()])
  members.value = membersRes.data
  categories.value = categoriesRes.data
})
</script>

<style scoped>
.report-section {
  margin-bottom: 24px;
}
.report-section h4 {
  margin-bottom: 8px;
  color: #303133;
  border-left: 3px solid #409eff;
  padding-left: 8px;
}
.abnormal-section {
  margin-top: 24px;
}
.abnormal-section h4 {
  margin-bottom: 12px;
  color: #e6a23c;
}
.abnormal {
  color: #f56c6c;
  font-weight: 600;
}
</style>
