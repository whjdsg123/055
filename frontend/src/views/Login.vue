<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-header">
        <span class="logo-icon">⚡</span>
        <h2>虚拟仿真实验平台</h2>
        <p>电路仿真实验教学系统</p>
      </div>

      <el-tabs v-model="activeTab" class="login-tabs" type="border-card">
        <el-tab-pane label="登录" name="login">
          <el-form
            :model="loginForm"
            :rules="loginRules"
            ref="loginFormRef"
            class="login-form"
          >
            <el-form-item prop="username">
              <el-input
                v-model="loginForm.username"
                placeholder="请输入用户名"
                prefix-icon="User"
                size="large"
                @keyup.enter="handleLogin"
              />
            </el-form-item>

            <el-form-item prop="password">
              <el-input
                v-model="loginForm.password"
                type="password"
                placeholder="请输入密码"
                prefix-icon="Lock"
                size="large"
                show-password
                @keyup.enter="handleLogin"
              />
            </el-form-item>

            <el-form-item>
              <el-checkbox v-model="rememberMe">记住我</el-checkbox>
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                size="large"
                :loading="loading"
                class="submit-btn"
                @click="handleLogin"
              >
                登录
              </el-button>
            </el-form-item>
          </el-form>

          <div class="demo-accounts">
            <p>演示账号：</p>
            <p class="account-info">教师: admin / admin123</p>
            <p class="account-info">学生: student1 / student123</p>
          </div>
        </el-tab-pane>

        <el-tab-pane label="注册" name="register">
          <el-form
            :model="registerForm"
            :rules="registerRules"
            ref="registerFormRef"
            class="login-form"
          >
            <el-form-item prop="username">
              <el-input
                v-model="registerForm.username"
                placeholder="请输入用户名"
                prefix-icon="User"
                size="large"
              />
            </el-form-item>

            <el-form-item prop="name">
              <el-input
                v-model="registerForm.name"
                placeholder="请输入真实姓名"
                prefix-icon="UserFilled"
                size="large"
              />
            </el-form-item>

            <el-form-item prop="role">
              <el-select v-model="registerForm.role" placeholder="选择角色" size="large" style="width: 100%;">
                <el-option label="学生" value="student" />
                <el-option label="教师" value="teacher" />
              </el-select>
            </el-form-item>

            <el-form-item prop="class" v-if="registerForm.role === 'student'">
              <el-input
                v-model="registerForm.class"
                placeholder="请输入班级（如：高一(1)班）"
                prefix-icon="OfficeBuilding"
                size="large"
              />
            </el-form-item>

            <el-form-item prop="studentId" v-if="registerForm.role === 'student'">
              <el-input
                v-model="registerForm.studentId"
                placeholder="请输入学号"
                prefix-icon="Reading"
                size="large"
              />
            </el-form-item>

            <el-form-item prop="email">
              <el-input
                v-model="registerForm.email"
                placeholder="请输入邮箱"
                prefix-icon="Message"
                size="large"
              />
            </el-form-item>

            <el-form-item prop="password">
              <el-input
                v-model="registerForm.password"
                type="password"
                placeholder="请输入密码（至少6位）"
                prefix-icon="Lock"
                size="large"
                show-password
              />
            </el-form-item>

            <el-form-item prop="confirmPassword">
              <el-input
                v-model="registerForm.confirmPassword"
                type="password"
                placeholder="请再次输入密码"
                prefix-icon="Lock"
                size="large"
                show-password
              />
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                size="large"
                :loading="loading"
                class="submit-btn"
                @click="handleRegister"
              >
                注册
              </el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useStore } from 'vuex'
import { ElMessage } from 'element-plus'
import { User, Lock, UserFilled, OfficeBuilding, Reading, Message } from '@element-plus/icons-vue'

export default {
  name: 'Login',
  components: {
    User, Lock, UserFilled, OfficeBuilding, Reading, Message
  },
  setup() {
    const router = useRouter()
    const route = useRoute()
    const store = useStore()

    const activeTab = ref('login')
    const loading = ref(false)
    const rememberMe = ref(false)

    const loginFormRef = ref(null)
    const loginForm = reactive({
      username: '',
      password: ''
    })

    const loginRules = {
      username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
      password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
    }

    const registerFormRef = ref(null)
    const registerForm = reactive({
      username: '',
      name: '',
      role: 'student',
      class: '',
      studentId: '',
      email: '',
      password: '',
      confirmPassword: ''
    })

    const validateConfirmPassword = (rule, value, callback) => {
      if (value !== registerForm.password) {
        callback(new Error('两次输入的密码不一致'))
      } else {
        callback()
      }
    }

    const registerRules = {
      username: [
        { required: true, message: '请输入用户名', trigger: 'blur' },
        { min: 3, message: '用户名至少3个字符', trigger: 'blur' }
      ],
      name: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }],
      password: [
        { required: true, message: '请输入密码', trigger: 'blur' },
        { min: 6, message: '密码至少6位', trigger: 'blur' }
      ],
      confirmPassword: [
        { required: true, message: '请再次输入密码', trigger: 'blur' },
        { validator: validateConfirmPassword, trigger: 'blur' }
      ],
      role: [{ required: true, message: '请选择角色', trigger: 'change' }]
    }

    const apiBase = '/api/auth'

    const handleLogin = async () => {
      if (!loginFormRef.value) return

      await loginFormRef.value.validate(async (valid) => {
        if (valid) {
          loading.value = true
          try {
            const response = await fetch(`${apiBase}/login`, {
              method: 'POST',
              headers: {
                'Content-Type': 'application/json'
              },
              body: JSON.stringify(loginForm)
            })

            const result = await response.json()

            if (result.success) {
              store.commit('SET_USER', result.data.user)
              store.commit('SET_TOKEN', result.data.access_token)
              store.commit('SET_REFRESH_TOKEN', result.data.refresh_token)

              if (rememberMe.value) {
                localStorage.setItem('token', result.data.access_token)
                localStorage.setItem('refreshToken', result.data.refresh_token)
                localStorage.setItem('user', JSON.stringify(result.data.user))
              }

              ElMessage.success('登录成功！')

              const redirect = route.query.redirect || '/'
              router.push(redirect)
            } else {
              ElMessage.error(result.message || '登录失败')
            }
          } catch (error) {
            console.error('登录错误:', error)
            ElMessage.error('网络错误，请稍后重试')
          } finally {
            loading.value = false
          }
        }
      })
    }

    const handleRegister = async () => {
      if (!registerFormRef.value) return

      await registerFormRef.value.validate(async (valid) => {
        if (valid) {
          loading.value = true
          try {
            const response = await fetch(`${apiBase}/register`, {
              method: 'POST',
              headers: {
                'Content-Type': 'application/json'
              },
              body: JSON.stringify({
                username: registerForm.username,
                password: registerForm.password,
                role: registerForm.role,
                name: registerForm.name,
                email: registerForm.email,
                class: registerForm.class,
                studentId: registerForm.studentId
              })
            })

            const result = await response.json()

            if (result.success) {
              ElMessage.success('注册成功！请登录')
              activeTab.value = 'login'
              loginForm.username = registerForm.username
              loginForm.password = ''
            } else {
              ElMessage.error(result.message || '注册失败')
            }
          } catch (error) {
            console.error('注册错误:', error)
            ElMessage.error('网络错误，请稍后重试')
          } finally {
            loading.value = false
          }
        }
      })
    }

    const checkAutoLogin = () => {
      const token = localStorage.getItem('token')
      const userStr = localStorage.getItem('user')
      
      if (token && userStr) {
        try {
          const user = JSON.parse(userStr)
          store.commit('SET_USER', user)
          store.commit('SET_TOKEN', token)
          
          const redirect = route.query.redirect || '/'
          router.push(redirect)
        } catch (e) {
          console.error('自动登录失败:', e)
        }
      }
    }

    onMounted(() => {
      checkAutoLogin()
    })

    return {
      activeTab,
      loading,
      rememberMe,
      loginFormRef,
      loginForm,
      loginRules,
      registerFormRef,
      registerForm,
      registerRules,
      handleLogin,
      handleRegister
    }
  }
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.login-box {
  width: 100%;
  max-width: 450px;
}

.login-header {
  text-align: center;
  margin-bottom: 30px;
  color: white;
}

.logo-icon {
  font-size: 48px;
  display: block;
  margin-bottom: 10px;
}

.login-header h2 {
  margin: 0 0 10px 0;
  font-size: 28px;
  font-weight: bold;
}

.login-header p {
  margin: 0;
  font-size: 14px;
  opacity: 0.8;
}

.login-tabs {
  background: white;
  border-radius: 12px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.login-form {
  padding: 20px;
}

.submit-btn {
  width: 100%;
}

.demo-accounts {
  margin-top: 20px;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 8px;
  font-size: 13px;
  color: #606266;
}

.demo-accounts p {
  margin: 5px 0;
}

.demo-accounts .account-info {
  font-family: 'Courier New', monospace;
  color: #409eff;
}
</style>
