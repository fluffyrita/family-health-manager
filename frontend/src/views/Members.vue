<template>
  <div>
    <div class="page-header">
      <h2>家庭成员管理</h2>
      <el-button type="primary" @click="showDialog = true">
        <el-icon><Plus /></el-icon>添加成员
      </el-button>
    </div>

    <el-table :data="members" stripe>
      <el-table-column prop="name" label="姓名" width="120" />
      <el-table-column prop="gender" label="性别" width="80">
        <template #default="{ row }">{{ row.gender === 'male' ? '男' : '女' }}</template>
      </el-table-column>
      <el-table-column prop="relationship" label="关系" width="100" />
      <el-table-column prop="birth_date" label="出生日期" width="130" />
      <el-table-column prop="blood_type" label="血型" width="80" />
      <el-table-column prop="record_count" label="记录数" width="80" />
      <el-table-column prop="alert_count" label="异常项" width="80">
        <template #default="{ row }">
          <el-tag v-if="row.alert_count > 0" type="danger" size="small">{{ row.alert_count }}</el-tag>
          <span v-else>0</span>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button size="small" @click="$router.push(`/members/${row.id}`)">详情</el-button>
          <el-button size="small" @click="editMember(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showDialog" :title="editingMember ? '编辑成员' : '添加成员'" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="姓名" required>
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="性别" required>
          <el-radio-group v-model="form.gender">
            <el-radio value="male">男</el-radio>
            <el-radio value="female">女</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="关系" required>
          <el-select v-model="form.relationship">
            <el-option label="本人" value="本人" />
            <el-option label="配偶" value="配偶" />
            <el-option label="父亲" value="父亲" />
            <el-option label="母亲" value="母亲" />
            <el-option label="儿子" value="儿子" />
            <el-option label="女儿" value="女儿" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="出生日期">
          <el-date-picker v-model="form.birth_date" type="date" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="血型">
          <el-select v-model="form.blood_type" clearable>
            <el-option label="A型" value="A" />
            <el-option label="B型" value="B" />
            <el-option label="AB型" value="AB" />
            <el-option label="O型" value="O" />
          </el-select>
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item label="既往病史">
          <el-input v-model="form.medical_history" type="textarea" :rows="3" placeholder="如：高血压、糖尿病等" />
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
import { getMembers, createMember, updateMember, deleteMember } from '../api/members'

const members = ref([])
const showDialog = ref(false)
const editingMember = ref(null)
const form = ref({ name: '', gender: 'male', relationship: '本人', birth_date: null, blood_type: null, phone: '', medical_history: '' })

const loadMembers = async () => {
  const { data } = await getMembers()
  members.value = data
}

const editMember = (member) => {
  editingMember.value = member
  form.value = { ...member }
  showDialog.value = true
}

const handleSubmit = async () => {
  if (!form.value.name) {
    ElMessage.warning('请输入姓名')
    return
  }
  if (editingMember.value) {
    await updateMember(editingMember.value.id, form.value)
    ElMessage.success('更新成功')
  } else {
    await createMember(form.value)
    ElMessage.success('添加成功')
  }
  showDialog.value = false
  editingMember.value = null
  form.value = { name: '', gender: 'male', relationship: '本人', birth_date: null, blood_type: null, phone: '', medical_history: '' }
  await loadMembers()
}

const handleDelete = async (member) => {
  await ElMessageBox.confirm(`确定删除 ${member.name} 及其所有健康数据？`, '确认删除', { type: 'warning' })
  await deleteMember(member.id)
  ElMessage.success('删除成功')
  await loadMembers()
}

onMounted(loadMembers)
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}
</style>
