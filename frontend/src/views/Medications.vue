<template>
  <div>
    <div class="page-header">
      <h2>用药记录</h2>
      <el-button type="primary" @click="showDialog = true">
        <el-icon><Plus /></el-icon>添加用药
      </el-button>
    </div>

    <el-row :gutter="16" class="filter-bar">
      <el-col :span="6">
        <el-select v-model="filterMember" placeholder="选择成员" clearable @change="loadData">
          <el-option v-for="m in members" :key="m.id" :label="m.name" :value="m.id" />
        </el-select>
      </el-col>
      <el-col :span="4">
        <el-switch v-model="activeOnly" active-text="仅在用" @change="loadData" />
      </el-col>
    </el-row>

    <el-table :data="records" stripe empty-text="暂无用药记录">
      <el-table-column label="成员" width="80">
        <template #default="{ row }">{{ getMemberName(row.member_id) }}</template>
      </el-table-column>
      <el-table-column prop="name" label="药品名称" width="150" />
      <el-table-column prop="dosage" label="剂量" width="120" />
      <el-table-column prop="frequency" label="频次" width="120" />
      <el-table-column prop="purpose" label="用途" />
      <el-table-column label="起止时间" width="200">
        <template #default="{ row }">
          {{ row.start_date || '—' }} ~ {{ row.end_date || '至今' }}
        </template>
      </el-table-column>
      <el-table-column label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
            {{ row.is_active ? '在用' : '已停' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button size="small" @click="editRecord(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showDialog" :title="editing ? '编辑用药' : '添加用药'" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="成员" required>
          <el-select v-model="form.member_id" placeholder="选择成员">
            <el-option v-for="m in members" :key="m.id" :label="m.name" :value="m.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="药品名称" required>
          <el-input v-model="form.name" placeholder="如：恩替卡韦" />
        </el-form-item>
        <el-form-item label="剂量">
          <el-input v-model="form.dosage" placeholder="如：0.5mg" />
        </el-form-item>
        <el-form-item label="频次">
          <el-input v-model="form.frequency" placeholder="如：每日一次" />
        </el-form-item>
        <el-form-item label="用途">
          <el-input v-model="form.purpose" placeholder="如：抗病毒" />
        </el-form-item>
        <el-form-item label="开始日期">
          <el-date-picker v-model="form.start_date" type="date" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="结束日期">
          <el-date-picker v-model="form.end_date" type="date" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.is_active" active-text="在用" inactive-text="已停" />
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
import { getMedications, createMedication, updateMedication, deleteMedication } from '../api/medications'
import { getMembers } from '../api/members'

const records = ref([])
const members = ref([])
const filterMember = ref(null)
const activeOnly = ref(false)
const showDialog = ref(false)
const editing = ref(null)
const form = ref(getEmptyForm())

function getEmptyForm() {
  return { member_id: null, name: '', dosage: '', frequency: '', purpose: '', start_date: null, end_date: null, is_active: true, notes: '' }
}

const getMemberName = (id) => members.value.find(m => m.id === id)?.name || ''

const loadData = async () => {
  const params = {}
  if (filterMember.value) params.member_id = filterMember.value
  if (activeOnly.value) params.active_only = true
  const { data } = await getMedications(params)
  records.value = data
}

const editRecord = (row) => {
  editing.value = row
  form.value = { ...row }
  showDialog.value = true
}

const handleSubmit = async () => {
  if (!form.value.member_id || !form.value.name) {
    ElMessage.warning('请填写成员和药品名称')
    return
  }
  if (editing.value) {
    await updateMedication(editing.value.id, form.value)
    ElMessage.success('更新成功')
  } else {
    await createMedication(form.value)
    ElMessage.success('添加成功')
  }
  showDialog.value = false
  editing.value = null
  form.value = getEmptyForm()
  await loadData()
}

const handleDelete = async (row) => {
  await ElMessageBox.confirm(`确定删除 ${row.name} 的用药记录？`, '确认', { type: 'warning' })
  await deleteMedication(row.id)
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
