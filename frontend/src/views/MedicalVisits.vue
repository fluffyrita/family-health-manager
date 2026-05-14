<template>
  <div>
    <div class="page-header">
      <h2>就医记录</h2>
      <el-button type="primary" @click="showDialog = true">
        <el-icon><Plus /></el-icon>添加就医
      </el-button>
    </div>

    <el-row :gutter="16" class="filter-bar">
      <el-col :span="6">
        <el-select v-model="filterMember" placeholder="选择成员" clearable @change="loadData">
          <el-option v-for="m in members" :key="m.id" :label="m.name" :value="m.id" />
        </el-select>
      </el-col>
    </el-row>

    <el-table :data="records" stripe empty-text="暂无就医记录">
      <el-table-column label="成员" width="80">
        <template #default="{ row }">{{ getMemberName(row.member_id) }}</template>
      </el-table-column>
      <el-table-column prop="visit_date" label="就诊日期" width="120" />
      <el-table-column prop="hospital" label="医院" width="160" />
      <el-table-column prop="department" label="科室" width="100" />
      <el-table-column prop="doctor" label="医生" width="80" />
      <el-table-column prop="diagnosis" label="诊断" />
      <el-table-column label="费用" width="80">
        <template #default="{ row }">{{ row.cost ? `¥${row.cost}` : '—' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button size="small" @click="editRecord(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showDialog" :title="editing ? '编辑就医记录' : '添加就医记录'" width="550px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="成员" required>
          <el-select v-model="form.member_id" placeholder="选择成员">
            <el-option v-for="m in members" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="就诊日期" required>
          <el-date-picker v-model="form.visit_date" type="date" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="医院">
          <el-input v-model="form.hospital" placeholder="如：XX市人民医院" />
        </el-form-item>
        <el-form-item label="科室">
          <el-input v-model="form.department" placeholder="如：内科、感染科" />
        </el-form-item>
        <el-form-item label="医生">
          <el-input v-model="form.doctor" />
        </el-form-item>
        <el-form-item label="诊断">
          <el-input v-model="form.diagnosis" type="textarea" :rows="2" placeholder="医生诊断结论" />
        </el-form-item>
        <el-form-item label="处方/医嘱">
          <el-input v-model="form.prescription" type="textarea" :rows="2" placeholder="开具的药物或医嘱" />
        </el-form-item>
        <el-form-item label="费用">
          <el-input-number v-model="form.cost" :precision="2" :min="0" placeholder="元" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.notes" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getMedicalVisits, createMedicalVisit, updateMedicalVisit, deleteMedicalVisit } from '../api/medical_visits'
import { getMembers } from '../api/members'

const records = ref([])
const members = ref([])
const filterMember = ref(null)
const showDialog = ref(false)
const editing = ref(null)
const form = ref(getEmptyForm())

function getEmptyForm() {
  return { member_id: null, visit_date: null, hospital: '', department: '', doctor: '', diagnosis: '', prescription: '', cost: null, notes: '' }
}

const getMemberName = (id) => members.value.find(m => m.id === id)?.name || ''

const loadData = async () => {
  const params = {}
  if (filterMember.value) params.member_id = filterMember.value
  const { data } = await getMedicalVisits(params)
  records.value = data
}

const editRecord = (row) => {
  editing.value = row
  form.value = { ...row }
  showDialog.value = true
}

const handleSubmit = async () => {
  if (!form.value.member_id || !form.value.visit_date) {
    ElMessage.warning('请填写成员和就诊日期')
    return
  }
  if (editing.value) {
    await updateMedicalVisit(editing.value.id, form.value)
    ElMessage.success('更新成功')
  } else {
    await createMedicalVisit(form.value)
    ElMessage.success('添加成功')
  }
  showDialog.value = false
  editing.value = null
  form.value = getEmptyForm()
  await loadData()
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm(`确定删除这条就医记录？`, '确认', { type: 'warning' })
  await deleteMedicalVisit(row.id)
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
</style>
