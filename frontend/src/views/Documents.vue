<template>
  <div>
    <div class="page-header">
      <h2>报告原件管理</h2>
      <el-button type="primary" @click="showDialog = true">
        <el-icon><Upload /></el-icon>上传报告
      </el-button>
    </div>

    <el-row :gutter="16" class="filter-bar">
      <el-col :span="6">
        <el-select v-model="filterMember" placeholder="选择成员" clearable @change="loadData">
          <el-option v-for="m in members" :key="m.id" :label="m.name" :value="m.id" />
        </el-select>
      </el-col>
      <el-col :span="6">
        <el-select v-model="filterType" placeholder="报告类型" clearable @change="loadData">
          <el-option label="体检报告" value="体检报告" />
          <el-option label="检验报告" value="检验报告" />
          <el-option label="影像报告" value="影像报告" />
          <el-option label="处方单" value="处方单" />
          <el-option label="其他" value="其他" />
        </el-select>
      </el-col>
    </el-row>

    <el-table :data="documents" stripe empty-text="暂无报告">
      <el-table-column label="成员" width="80">
        <template #default="{ row }">{{ getMemberName(row.member_id) }}</template>
      </el-table-column>
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="doc_type" label="类型" width="100" />
      <el-table-column prop="file_name" label="文件名" width="180" />
      <el-table-column prop="report_date" label="报告日期" width="120" />
      <el-table-column prop="hospital" label="医院" width="140" />
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button size="small" type="primary" @click="previewDoc(row)">预览</el-button>
          <el-button size="small" @click="downloadDoc(row)">下载</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showDialog" title="上传报告原件" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="成员" required>
          <el-select v-model="form.member_id" placeholder="选择成员">
            <el-option v-for="m in members" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="标题" required>
          <el-input v-model="form.title" placeholder="如：2025年体检报告" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="form.doc_type">
            <el-option label="体检报告" value="体检报告" />
            <el-option label="检验报告" value="检验报告" />
            <el-option label="影像报告" value="影像报告" />
            <el-option label="处方单" value="处方单" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="报告日期">
          <el-date-picker v-model="form.report_date" type="date" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="医院">
          <el-input v-model="form.hospital" />
        </el-form-item>
        <el-form-item label="文件" required>
          <el-upload
            :auto-upload="false"
            :limit="1"
            :on-change="handleFileChange"
            accept=".pdf,.jpg,.jpeg,.png,.bmp"
          >
            <el-button type="primary">选择文件</el-button>
            <template #tip>
              <div class="upload-tip">支持 PDF、JPG、PNG 格式</div>
            </template>
          </el-upload>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.notes" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="uploading">上传</el-button>
      </template>
    </el-dialog>
    <!-- PDF 预览弹窗 -->
    <el-dialog v-model="showPdfPreview" :title="pdfPreviewTitle" width="90vw" top="2vh" destroy-on-close>
      <iframe :src="pdfPreviewUrl" class="pdf-iframe" />
    </el-dialog>

    <!-- 图片全屏预览 -->
    <el-image-viewer
      v-if="showImageViewer"
      :url-list="imagePreviewList"
      :initial-index="imagePreviewIndex"
      @close="showImageViewer = false"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ElImageViewer } from 'element-plus'
import { getDocuments, uploadDocument, deleteDocument, getDocumentDownloadUrl } from '../api/documents'
import { getMembers } from '../api/members'

const documents = ref([])
const members = ref([])
const filterMember = ref(null)
const filterType = ref(null)
const showDialog = ref(false)
const uploading = ref(false)
const selectedFile = ref(null)
const form = ref(getEmptyForm())

// 预览状态
const showPdfPreview = ref(false)
const pdfPreviewUrl = ref('')
const pdfPreviewTitle = ref('')
const showImageViewer = ref(false)
const imagePreviewList = ref([])
const imagePreviewIndex = ref(0)

function getEmptyForm() {
  return { member_id: null, title: '', doc_type: '体检报告', report_date: null, hospital: '', notes: '' }
}

const getMemberName = (id) => members.value.find(m => m.id === id)?.name || ''

const handleFileChange = (uploadFile) => {
  selectedFile.value = uploadFile.raw
}

const loadData = async () => {
  const params = {}
  if (filterMember.value) params.member_id = filterMember.value
  if (filterType.value) params.doc_type = filterType.value
  const { data } = await getDocuments(params)
  documents.value = data
}

const handleSubmit = async () => {
  if (!form.value.member_id || !form.value.title || !selectedFile.value) {
    ElMessage.warning('请填写成员、标题并选择文件')
    return
  }
  uploading.value = true
  try {
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    formData.append('member_id', form.value.member_id)
    formData.append('title', form.value.title)
    formData.append('doc_type', form.value.doc_type)
    if (form.value.report_date) formData.append('report_date', form.value.report_date)
    if (form.value.hospital) formData.append('hospital', form.value.hospital)
    if (form.value.notes) formData.append('notes', form.value.notes)
    await uploadDocument(formData)
    ElMessage.success('上传成功')
    showDialog.value = false
    form.value = getEmptyForm()
    selectedFile.value = null
    await loadData()
  } catch (e) {
    ElMessage.error('上传失败')
  } finally {
    uploading.value = false
  }
}

const getPreviewUrl = (row) => `/api/documents/${row.id}/view`

const isImageFile = (fileName) => {
  const ext = fileName.split('.').pop().toLowerCase()
  return ['jpg', 'jpeg', 'png', 'bmp'].includes(ext)
}

const isPdfFile = (fileName) => {
  return fileName.split('.').pop().toLowerCase() === 'pdf'
}

const previewDoc = (row) => {
  if (isPdfFile(row.file_name)) {
    pdfPreviewUrl.value = getPreviewUrl(row)
    pdfPreviewTitle.value = row.title || row.file_name
    showPdfPreview.value = true
  } else if (isImageFile(row.file_name)) {
    // 收集同成员同日期的所有图片，支持翻页浏览
    const sameGroup = documents.value.filter(
      d => d.member_id === row.member_id && d.report_date === row.report_date && isImageFile(d.file_name)
    )
    imagePreviewList.value = sameGroup.map(d => getPreviewUrl(d))
    imagePreviewIndex.value = sameGroup.findIndex(d => d.id === row.id)
    if (imagePreviewIndex.value < 0) imagePreviewIndex.value = 0
    showImageViewer.value = true
  } else {
    // 不支持的格式，直接下载
    downloadDoc(row)
  }
}

const downloadDoc = (row) => {
  window.open(getDocumentDownloadUrl(row.id), '_blank')
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm(`确定删除「${row.title}」？`, '确认', { type: 'warning' })
  await deleteDocument(row.id)
  ElMessage.success('删除成功')
  await loadData()
}

onMounted(async () => {
  const { data } = await getMembers()
  members.value = data
  await loadData()
})
</script>

<style scoped>
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
.filter-bar { margin-bottom: 16px; }
.upload-tip { font-size: 12px; color: #909399; margin-top: 4px; }
.pdf-iframe { width: 100%; height: 80vh; border: none; }
</style>
