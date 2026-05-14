<template>
  <div>
    <div class="page-header">
      <h2>家庭成员概览</h2>
      <el-button type="primary" @click="showAdd">
        <el-icon><Plus /></el-icon>添加成员
      </el-button>
    </div>

    <el-row :gutter="16" v-if="members.length">
      <el-col :span="8" v-for="m in members" :key="m.id">
        <el-card class="member-card" shadow="hover" @click="goToMember(m.id)">
          <div class="card-header">
            <el-avatar :size="48" :style="{ background: m.avatar_color || '#4A90D9' }">
              {{ m.name.charAt(0) }}
            </el-avatar>
            <div class="card-info">
              <h3>{{ m.name }}</h3>
              <el-tag size="small">{{ m.relationship }}</el-tag>
              <span v-if="getAge(m.birth_date) !== null" class="age-text">{{ getAge(m.birth_date) }}岁</span>
            </div>
            <el-dropdown trigger="click" @command="handleCommand($event, m)" @click.stop>
              <el-button text><el-icon><MoreFilled /></el-icon></el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="edit">编辑</el-dropdown-item>
                  <el-dropdown-item command="delete" divided>删除</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
          <div class="card-stats">
            <div class="stat">
              <span class="stat-value">{{ m.record_count }}</span>
              <span class="stat-label">记录数</span>
            </div>
            <div class="stat">
              <span class="stat-value" :class="{ abnormal: m.alert_count > 0 }">{{ m.alert_count }}</span>
              <span class="stat-label">异常项</span>
            </div>
            <div class="stat">
              <span class="stat-value small">{{ m.latest_record_date || '暂无' }}</span>
              <span class="stat-label">最近检查</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-empty v-else description="暂无家庭成员">
      <el-button type="primary" @click="showAdd">添加成员</el-button>
    </el-empty>

    <el-dialog v-model="showDialog" :title="editing ? '编辑成员' : '添加成员'" width="500px">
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
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getMembers, createMember, updateMember, deleteMember } from '../api/members'

const router = useRouter()
const members = ref([])
const showDialog = ref(false)
const editing = ref(null)
const form = ref(getEmptyForm())

function getEmptyForm() {
  return { name: '', gender: 'male', relationship: '本人', birth_date: null, blood_type: null, phone: '' }
}

const goToMember = (id) => router.push(`/members/${id}`)

const getAge = (birthDate) => {
  if (!birthDate) return null
  const today = new Date()
  const birth = new Date(birthDate)
  let age = today.getFullYear() - birth.getFullYear()
  const monthDiff = today.getMonth() - birth.getMonth()
  if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birth.getDate())) {
    age--
  }
  return age >= 0 ? age : null
}

const loadMembers = async () => {
  const { data } = await getMembers()
  members.value = data
  if (window.__refreshSidebarMembers) window.__refreshSidebarMembers()
}

const showAdd = () => {
  editing.value = null
  form.value = getEmptyForm()
  showDialog.value = true
}

const handleCommand = (cmd, member) => {
  if (cmd === 'edit') {
    editing.value = member
    form.value = { ...member }
    showDialog.value = true
  } else if (cmd === 'delete') {
    ElMessageBox.confirm(`确定删除 ${member.name} 及其所有健康数据？`, '确认删除', { type: 'warning' })
      .then(async () => {
        await deleteMember(member.id)
        ElMessage.success('删除成功')
        await loadMembers()
      })
  }
}

const handleSubmit = async () => {
  if (!form.value.name) {
    ElMessage.warning('请输入姓名')
    return
  }
  if (editing.value) {
    await updateMember(editing.value.id, form.value)
    ElMessage.success('更新成功')
  } else {
    await createMember(form.value)
    ElMessage.success('添加成功')
  }
  showDialog.value = false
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
.member-card {
  margin-bottom: 16px;
  cursor: pointer;
  transition: transform 0.2s;
}
.member-card:hover {
  transform: translateY(-2px);
}
.card-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 16px;
}
.card-info {
  flex: 1;
}
.card-info h3 {
  margin: 0 0 4px;
  font-size: 16px;
}
.age-text {
  font-size: 12px;
  color: #909399;
  margin-left: 6px;
}
.card-stats {
  display: flex;
  justify-content: space-around;
  text-align: center;
  padding-top: 12px;
  border-top: 1px solid #ebeef5;
}
.stat-value {
  display: block;
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}
.stat-value.abnormal {
  color: #f56c6c;
}
.stat-value.small {
  font-size: 12px;
}
.stat-label {
  font-size: 12px;
  color: #909399;
}
</style>
