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
        <div class="header-right">
          <template v-if="isAuthenticated">
            <el-dropdown @command="handleCommand">
              <span class="user-info">
                <el-avatar :size="32" class="user-avatar">
                  {{ user?.name?.charAt(0) || 'U' }}
                </el-avatar>
                <span class="user-name">{{ user?.name || user?.username }}</span>
                <el-tag :type="user?.role === 'teacher' ? 'success' : 'warning'" size="small">
                  {{ user?.role === 'teacher' ? '教师' : '学生' }}
                </el-tag>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">
                    <el-icon><User /></el-icon> 个人信息
                  </el-dropdown-item>
                  <el-dropdown-item divided command="logout">
                    <el-icon><SwitchButton /></el-icon> 退出登录
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
          <template v-else>
            <el-button type="primary" plain size="small" @click="goToLogin">
              <el-icon><User /></el-icon> 登录/注册
            </el-button>
          </template>
        </div>
      </el-header>
      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script>
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useStore } from 'vuex'
import { ElMessageBox, ElMessage } from 'element-plus'
import { User, SwitchButton } from '@element-plus/icons-vue'

export default {
  name: 'App',
  components: {
    User, SwitchButton
  },
  setup() {
    const route = useRoute()
    const router = useRouter()
    const store = useStore()

    const activeMenu = computed(() => route.path)
    const isTeacher = computed(() => store.getters.isTeacher)
    const isAuthenticated = computed(() => store.getters.isAuthenticated)
    const user = computed(() => store.getters.user)

    const checkStoredAuth = () => {
      const token = localStorage.getItem('token')
      const userStr = localStorage.getItem('user')
      
      if (token && userStr && !store.state.isAuthenticated) {
        try {
          const userData = JSON.parse(userStr)
          store.commit('SET_USER', userData)
          store.commit('SET_TOKEN', token)
        } catch (e) {
          console.error('恢复登录状态失败:', e)
        }
      }
    }

    const goToLogin = () => {
      router.push('/login')
    }

    const handleCommand = (command) => {
      if (command === 'logout') {
        ElMessageBox.confirm(
          '确定要退出登录吗？',
          '确认退出',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning'
          }
        ).then(() => {
          store.commit('LOGOUT')
          ElMessage.success('已退出登录')
          router.push('/login')
        }).catch(() => {})
      } else if (command === 'profile') {
        ElMessage.info('个人信息开发中...')
      }
    }

    onMounted(() => {
      checkStoredAuth()
    })

    return {
      activeMenu,
      isTeacher,
      isAuthenticated,
      user,
      goToLogin,
      handleCommand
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
  flex: 1;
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

.header-right {
  display: flex;
  align-items: center;
  margin-left: 20px;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 5px 10px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.1);
  transition: all 0.3s;
}

.user-info:hover {
  background: rgba(255, 255, 255, 0.2);
}

.user-avatar {
  background: linear-gradient(135deg, #ff6b6b, #ffa502);
  color: white;
  font-weight: bold;
}

.user-name {
  color: white;
  margin-left: 10px;
  margin-right: 10px;
  font-size: 14px;
}

.app-main {
  padding: 20px;
  min-height: calc(100vh - 60px);
}
</style>
