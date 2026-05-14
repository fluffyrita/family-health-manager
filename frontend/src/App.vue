<template>
  <el-container class="app-container">
    <el-aside width="220px" class="app-aside">
      <div class="logo">
        <el-icon size="24"><FirstAidKit /></el-icon>
        <span>家庭健康管理</span>
      </div>
      <el-menu
        :default-active="route.path"
        router
        class="app-menu"
      >
        <el-menu-item index="/">
          <el-icon><House /></el-icon>
          <span>概览</span>
        </el-menu-item>
        <el-menu-item index="/chat">
          <el-icon><ChatDotRound /></el-icon>
          <span>健康助手</span>
        </el-menu-item>
        <el-menu-item index="/documents">
          <el-icon><Folder /></el-icon>
          <span>报告原件</span>
        </el-menu-item>
      </el-menu>

      <div class="member-section">
        <div class="section-title">家庭成员</div>
        <el-menu :default-active="route.path" router class="app-menu member-menu">
          <el-menu-item
            v-for="m in members"
            :key="m.id"
            :index="`/members/${m.id}`"
          >
            <el-avatar :size="24" :style="{ background: m.avatar_color || '#4A90D9', fontSize: '12px' }">
              {{ m.name.charAt(0) }}
            </el-avatar>
            <span style="margin-left: 8px;">{{ m.name }}</span>
          </el-menu-item>
        </el-menu>
      </div>
    </el-aside>
    <el-main class="app-main">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getMembers } from './api/members'

const route = useRoute()
const members = ref([])

const loadMembers = async () => {
  try {
    const { data } = await getMembers()
    members.value = data
  } catch (e) {}
}

onMounted(loadMembers)

window.__refreshSidebarMembers = loadMembers
</script>

<style scoped>
.app-container {
  height: 100vh;
}
.app-aside {
  background: #1d1e2c;
  color: #fff;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}
.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 20px 16px;
  font-size: 16px;
  font-weight: 600;
  color: #fff;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}
.app-menu {
  border-right: none;
  background: transparent;
}
.app-menu .el-menu-item {
  color: rgba(255,255,255,0.75);
}
.app-menu .el-menu-item:hover,
.app-menu .el-menu-item.is-active {
  background: rgba(255,255,255,0.08);
  color: #fff;
}
.member-section {
  margin-top: 8px;
  border-top: 1px solid rgba(255,255,255,0.1);
  padding-top: 8px;
}
.section-title {
  padding: 8px 20px;
  font-size: 12px;
  color: rgba(255,255,255,0.45);
  text-transform: uppercase;
  letter-spacing: 1px;
}
.member-menu .el-menu-item {
  height: 40px;
  line-height: 40px;
}
.app-main {
  background: #f5f7fa;
  overflow-y: auto;
}
</style>
