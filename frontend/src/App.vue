<template>
  <div id="app">
    <el-container>
      <el-header class="app-header">
        <div class="header-title">
          <span class="title-icon">⚡</span>
          <span class="title-text">虚拟仿真实验平台</span>
        </div>
        <el-menu
          :default-active="activeMenu"
          mode="horizontal"
          router
          class="header-menu"
        >
          <el-menu-item index="/">实验平台</el-menu-item>
          <el-menu-item index="/experiments">实验任务</el-menu-item>
          <el-menu-item index="/reports">实验报告</el-menu-item>
          <el-menu-item index="/teacher" v-if="isTeacher">教师端</el-menu-item>
        </el-menu>
      </el-header>
      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useStore } from 'vuex'

export default {
  name: 'App',
  setup() {
    const route = useRoute()
    const store = useStore()

    const activeMenu = computed(() => route.path)
    const isTeacher = computed(() => store.getters.isTeacher)

    return {
      activeMenu,
      isTeacher
    }
  }
}
</script>

<style>
#app {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  min-height: 100vh;
  background-color: #f5f7fa;
}

.app-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  height: 60px;
  display: flex;
  align-items: center;
  padding: 0 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.header-title {
  display: flex;
  align-items: center;
  margin-right: 30px;
}

.title-icon {
  font-size: 24px;
  margin-right: 10px;
}

.title-text {
  color: white;
  font-size: 20px;
  font-weight: bold;
}

.header-menu {
  background: transparent;
  border-bottom: none;
}

.header-menu .el-menu-item {
  color: rgba(255, 255, 255, 0.8);
  border-bottom: none;
  transition: all 0.3s;
}

.header-menu .el-menu-item:hover,
.header-menu .el-menu-item.is-active {
  color: white;
  background-color: rgba(255, 255, 255, 0.1);
  border-bottom: none;
}

.app-main {
  padding: 20px;
  min-height: calc(100vh - 60px);
}
</style>
