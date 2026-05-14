<template>
  <div>
    <div class="page-header">
      <h2>报告上传识别</h2>
      <p>上传医疗检查报告截图，自动识别并提取数据</p>
    </div>

    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header><span>上传报告</span></template>
          <el-form label-width="80px">
            <el-form-item label="成员" required>
              <el-select v-model="memberId" placeholder="选择成员">
                <el-option v-for="m in members" :key="m.id" :label="m.name" :value="m.id" />
              </el-select>
            </el-form-item>
            <el-form-item label="报告图片">
              <el-upload
                ref="uploadRef"
                :auto-upload="false"
                :limit="1"
                accept="image/*"
                :on-change="handleFileChange"
                drag
              >
                <el-icon size="40"><Upload /></el-icon>
                <div>将图片拖到此处，或点击上传</div>
              </el-upload>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleUpload" :loading="uploading" :disabled="!memberId || !file">
                开始识别
              </el-button>
            </el-form-item>
          </el-form>

          <div v-if="previewUrl" class="preview-box">
            <img :src="previewUrl" alt="报告预览" />
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card v-if="ocrResult">
          <template #header>
            <div style="display:flex; justify-content:space-between; align-items:center">
              <span>识别结果</span>
              <el-tag v-if="ocrResult.report_type">{{ ocrResult.report_type }}</el-tag>
            </div>
          </template>

          <el-form label-width="80px">
            <el-form-item label="检查日期">
              <el-date-picker v-model="confirmDate" type="date" value-format="YYYY-MM-DD" />
            </el-form-item>
          </el-form>

          <el-table :data="ocrResult.parsed_metrics" stripe size="small">
            <el-table-column prop="metric_name" label="指标" width="120" />
            <el-table-column label="数值" width="100">
              <template #default="{ row, $index }">
                <el-input v-model="editableMetrics[$index].value_numeric" size="small" />
              </template>
            </el-table-column>
            <el-table-column prop="unit" label="单位" width="80" />
            <el-table-column prop="reference_range" label="参考范围" />
          </el-table>

          <div style="margin-top: 16px; text-align: right">
            <el-button type="primary" @click="handleConfirm" :loading="confirming">确认保存</el-button>
          </div>

          <el-collapse style="margin-top:16px">
            <el-collapse-item title="OCR原始文本">
              <pre class="ocr-text">{{ ocrResult.extracted_text }}</pre>
            </el-collapse-item>
          </el-collapse>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getMembers } from '../api/members'
import { uploadReport, confirmReport } from '../api/ocr'

const members = ref([])
const memberId = ref(null)
const file = ref(null)
const previewUrl = ref(null)
const uploading = ref(false)
const confirming = ref(false)
const ocrResult = ref(null)
const editableMetrics = ref([])
const confirmDate = ref(new Date().toISOString().slice(0, 10))

const handleFileChange = (uploadFile) => {
  file.value = uploadFile.raw
  previewUrl.value = URL.createObjectURL(uploadFile.raw)
}

const handleUpload = async () => {
  if (!memberId.value || !file.value) return
  uploading.value = true
  try {
    const formData = new FormData()
    formData.append('member_id', memberId.value)
    formData.append('file', file.value)
    const { data } = await uploadReport(formData)
    ocrResult.value = data
    editableMetrics.value = data.parsed_metrics.map(m => ({
      ...m,
      value_numeric: m.value_numeric ?? m.value,
    }))
    ElMessage.success('识别完成，请确认数据')
  } catch (e) {
    ElMessage.error('识别失败: ' + (e.response?.data?.detail || e.message))
  } finally {
    uploading.value = false
  }
}

const handleConfirm = async () => {
  confirming.value = true
  try {
    const metrics = editableMetrics.value.map(m => ({
      metric_name: m.metric_name,
      value_numeric: parseFloat(m.value_numeric) || null,
      value_text: m.value,
    }))
    await confirmReport(ocrResult.value.report_id, {
      member_id: memberId.value,
      recorded_at: confirmDate.value,
      metrics,
    })
    ElMessage.success('数据已保存')
    ocrResult.value = null
    editableMetrics.value = []
    file.value = null
    previewUrl.value = null
  } catch (e) {
    ElMessage.error('保存失败')
  } finally {
    confirming.value = false
  }
}

onMounted(async () => {
  const { data } = await getMembers()
  members.value = data
})
</script>

<style scoped>
.preview-box {
  margin-top: 16px;
  text-align: center;
}
.preview-box img {
  max-width: 100%;
  max-height: 400px;
  border-radius: 8px;
  border: 1px solid #ebeef5;
}
.ocr-text {
  font-size: 12px;
  white-space: pre-wrap;
  word-break: break-all;
  max-height: 200px;
  overflow-y: auto;
  background: #f5f7fa;
  padding: 12px;
  border-radius: 4px;
}
</style>
