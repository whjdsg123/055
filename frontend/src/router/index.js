import { createRouter, createWebHistory } from 'vue-router'
import CircuitSimulator from '../views/CircuitSimulator.vue'
import Experiments from '../views/Experiments.vue'
import Reports from '../views/Reports.vue'
import TeacherDashboard from '../views/TeacherDashboard.vue'

const routes = [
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
    meta: { title: '教师端' }
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = to.meta.title || '虚拟仿真实验平台'
  next()
})

export default router
