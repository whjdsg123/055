import { createRouter, createWebHistory } from 'vue-router'
import { useStore } from 'vuex'
import CircuitSimulator from '../views/CircuitSimulator.vue'
import Experiments from '../views/Experiments.vue'
import Reports from '../views/Reports.vue'
import TeacherDashboard from '../views/TeacherDashboard.vue'
import Login from '../views/Login.vue'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { title: '登录 - 虚拟仿真实验平台', guest: true }
  },
  {
    path: '/',
    name: 'CircuitSimulator',
    component: CircuitSimulator,
    meta: { title: '电路仿真实验平台' }
  },
  {
    path: '/experiments',
    name: 'Experiments',
    component: Experiments,
    meta: { title: '实验任务' }
  },
  {
    path: '/reports',
    name: 'Reports',
    component: Reports,
    meta: { title: '实验报告' }
  },
  {
    path: '/teacher',
    name: 'TeacherDashboard',
    component: TeacherDashboard,
    meta: { title: '教师端', requiresAuth: true, requiresTeacher: true }
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

router.beforeEach(async (to, from, next) => {
  document.title = to.meta.title || '虚拟仿真实验平台'

  const store = useStore()
  
  const token = localStorage.getItem('token')
  const userStr = localStorage.getItem('user')
  
  if (token && userStr && !store.state.isAuthenticated) {
    try {
      const user = JSON.parse(userStr)
      store.commit('SET_USER', user)
      store.commit('SET_TOKEN', token)
    } catch (e) {
      console.error('恢复登录状态失败:', e)
    }
  }

  if (to.meta.guest && store.state.isAuthenticated) {
    next('/')
    return
  }

  if (to.meta.requiresAuth && !store.state.isAuthenticated) {
    next({
      path: '/login',
      query: { redirect: to.fullPath }
    })
    return
  }

  if (to.meta.requiresTeacher && !store.getters.isTeacher) {
    next('/')
    return
  }

  next()
})

export default router
