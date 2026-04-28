<template>
  <div class="teacher-dashboard">
    <el-row :gutter="20">
      <el-col :span="24">
        <div class="page-header">
          <h2>教师端管理后台</h2>
          <el-button type="primary" @click="addNewExperiment">
            <el-icon><Plus /></el-icon> 发布新实验
          </el-button>
        </div>
      </el-col>
    </el-row>

    <el-tabs v-model="activeTab" type="border-card">
      <el-tab-pane label="实验管理" name="experiments">
        <div class="tab-content">
          <el-table :data="teacherExperiments" style="width: 100%" border>
            <el-table-column prop="id" label="实验编号" width="100" />
            <el-table-column prop="title" label="实验名称" min-width="150" />
            <el-table-column prop="difficulty" label="难度" width="100">
              <template #default="scope">
                <el-tag :type="getDifficultyType(scope.row.difficulty)">
                  {{ scope.row.difficulty }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="submitCount" label="提交人数" width="100" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag :type="scope.row.isActive ? 'success' : 'info'">
                  {{ scope.row.isActive ? '进行中' : '已结束' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" fixed="right" width="200">
              <template #default="scope">
                <el-button type="primary" link @click="editExperiment(scope.row)">
                  <el-icon><Edit /></el-icon> 编辑
                </el-button>
                <el-button type="warning" link @click="toggleStatus(scope.row)">
                  <el-icon><Warning /></el-icon> {{ scope.row.isActive ? '结束' : '启用' }}
                </el-button>
                <el-button type="danger" link @click="deleteExperiment(scope.row)">
                  <el-icon><Delete /></el-icon> 删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>

      <el-tab-pane label="学生作品" name="submissions">
        <div class="tab-content">
          <el-row :gutter="20" style="margin-bottom: 20px;">
            <el-col :span="6">
              <el-select v-model="filterExperiment" placeholder="选择实验" clearable style="width: 100%;">
                <el-option
                  v-for="exp in teacherExperiments"
                  :key="exp.id"
                  :label="exp.title"
                  :value="exp.id"
                />
              </el-select>
            </el-col>
            <el-col :span="6">
              <el-select v-model="filterStatus" placeholder="选择状态" clearable style="width: 100%;">
                <el-option label="草稿" value="draft" />
                <el-option label="已提交" value="submitted" />
                <el-option label="已评分" value="graded" />
              </el-select>
            </el-col>
            <el-col :span="6">
              <el-button type="primary" @click="applyFilter">
                <el-icon><Search /></el-icon> 筛选
              </el-button>
            </el-col>
          </el-row>

          <el-table :data="filteredSubmissions" style="width: 100%" border>
            <el-table-column prop="studentName" label="学生姓名" width="120" />
            <el-table-column prop="experimentName" label="实验名称" min-width="150" />
            <el-table-column prop="submitTime" label="提交时间" width="180">
              <template #default="scope">
                {{ formatTime(scope.row.submitTime) }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="100">
              <template #default="scope">
                <el-tag :type="getStatusType(scope.row.status)">
                  {{ getStatusText(scope.row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="score" label="评分" width="100">
              <template #default="scope">
                <span v-if="scope.row.score !== undefined && scope.row.score !== null">
                  {{ scope.row.score }} 分
                </span>
                <span v-else class="text-gray">未评分</span>
              </template>
            </el-table-column>
            <el-table-column label="操作" fixed="right" width="250">
              <template #default="scope">
                <el-button type="primary" link @click="viewSubmission(scope.row)">
                  <el-icon><View /></el-icon> 查看
                </el-button>
                <el-button
                  type="warning"
                  link
                  @click="gradeSubmission(scope.row)"
                  :disabled="scope.row.status === 'graded'"
                >
                  <el-icon><EditPen /></el-icon> 评分
                </el-button>
                <el-button type="info" link @click="viewCircuit(scope.row)">
                  <el-icon><Picture /></el-icon> 电路图
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>

      <el-tab-pane label="元件参数设置" name="elements">
        <div class="tab-content">
          <div class="element-config-header">
            <span>自定义元件参数，修改后新添加的元件将使用新的默认值</span>
            <el-button type="primary" @click="loadElementConfig" :loading="loadingElements">
              <el-icon><Refresh /></el-icon> 刷新配置
            </el-button>
          </div>
          
          <el-row :gutter="20">
            <el-col :span="8" v-for="element in editableElements" :key="element.type">
              <el-card class="element-config-card">
                <template #header>
                  <div class="card-header">
                    <span class="element-icon">{{ element.icon }}</span>
                    <span class="element-name">{{ element.name }}</span>
                  </div>
                </template>

                <el-form label-width="100px">
                  <el-form-item label="默认电压" v-if="element.defaultVoltage !== undefined">
                    <el-input-number
                      v-model="element.defaultVoltage"
                      :min="element.minVoltage || 0"
                      :max="element.maxVoltage || 100"
                      :step="0.5"
                      :precision="1"
                      style="width: 140px;"
                    />
                    <span class="unit">V</span>
                    <div class="range-hint">
                      范围: {{ element.minVoltage || 0 }} - {{ element.maxVoltage || 100 }} V
                    </div>
                  </el-form-item>
                  <el-form-item label="默认电阻" v-if="element.defaultResistance !== undefined">
                    <el-input-number
                      v-model="element.defaultResistance"
                      :min="element.minResistance || 0"
                      :max="element.maxResistance || 10000"
                      :step="1"
                      style="width: 140px;"
                    />
                    <span class="unit">Ω</span>
                    <div class="range-hint">
                      范围: {{ element.minResistance || 0 }} - {{ element.maxResistance || 10000 }} Ω
                    </div>
                  </el-form-item>
                  <el-form-item label="引脚数量" v-if="element.pins">
                    <el-input-number v-model="element.pins" :min="2" :max="4" />
                  </el-form-item>
                  <el-form-item label="最小电压" v-if="element.defaultVoltage !== undefined">
                    <el-input-number
                      v-model="element.minVoltage"
                      :min="0"
                      :max="1000"
                      :step="0.5"
                      style="width: 140px;"
                    />
                    <span class="unit">V</span>
                  </el-form-item>
                  <el-form-item label="最大电压" v-if="element.defaultVoltage !== undefined">
                    <el-input-number
                      v-model="element.maxVoltage"
                      :min="0"
                      :max="10000"
                      :step="1"
                      style="width: 140px;"
                    />
                    <span class="unit">V</span>
                  </el-form-item>
                  <el-form-item label="最小电阻" v-if="element.defaultResistance !== undefined">
                    <el-input-number
                      v-model="element.minResistance"
                      :min="0"
                      :max="10000"
                      :step="1"
                      style="width: 140px;"
                    />
                    <span class="unit">Ω</span>
                  </el-form-item>
                  <el-form-item label="最大电阻" v-if="element.defaultResistance !== undefined">
                    <el-input-number
                      v-model="element.maxResistance"
                      :min="0"
                      :max="100000"
                      :step="10"
                      style="width: 140px;"
                    />
                    <span class="unit">Ω</span>
                  </el-form-item>
                </el-form>

                <template #footer>
                  <el-button type="primary" size="small" @click="saveElementConfig(element)" :loading="element.saving">
                    <el-icon><Check /></el-icon> 保存设置
                  </el-button>
                  <el-button size="small" @click="resetElementConfig(element)">
                    <el-icon><RefreshRight /></el-icon> 重置
                  </el-button>
                </template>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </el-tab-pane>

      <el-tab-pane label="数据统计" name="statistics">
        <div class="tab-content">
          <el-row :gutter="20">
            <el-col :span="6">
              <el-card shadow="hover" class="stat-card">
                <div class="stat-content">
                  <div class="stat-icon experiment-icon">📚</div>
                  <div class="stat-info">
                    <div class="stat-value">{{ statistics.totalExperiments }}</div>
                    <div class="stat-label">实验总数</div>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card shadow="hover" class="stat-card">
                <div class="stat-content">
                  <div class="stat-icon student-icon">👥</div>
                  <div class="stat-info">
                    <div class="stat-value">{{ statistics.totalStudents }}</div>
                    <div class="stat-label">学生总数</div>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card shadow="hover" class="stat-card">
                <div class="stat-content">
                  <div class="stat-icon submission-icon">📝</div>
                  <div class="stat-info">
                    <div class="stat-value">{{ statistics.totalSubmissions }}</div>
                    <div class="stat-label">提交总数</div>
                  </div>
                </div>
              </el-card>
            </el-col>
            <el-col :span="6">
              <el-card shadow="hover" class="stat-card">
                <div class="stat-content">
                  <div class="stat-icon score-icon">⭐</div>
                  <div class="stat-info">
                    <div class="stat-value">{{ statistics.avgScore }}%</div>
                    <div class="stat-label">平均得分率</div>
                  </div>
                </div>
              </el-card>
            </el-col>
          </el-row>

          <el-row :gutter="20" style="margin-top: 20px;">
            <el-col :span="12">
              <el-card>
                <template #header>
                  <span>实验完成情况</span>
                </template>
                <div class="chart-placeholder">
                  <el-empty description="图表组件占位" />
                </div>
              </el-card>
            </el-col>
            <el-col :span="12">
              <el-card>
                <template #header>
                  <span>分数分布</span>
                </template>
                <div class="chart-placeholder">
                  <el-empty description="图表组件占位" />
                </div>
              </el-card>
            </el-col>
          </el-row>
        </div>
      </el-tab-pane>
    </el-tabs>

    <el-dialog
      v-model="experimentDialogVisible"
      :title="isEditingExperiment ? '编辑实验' : '发布新实验'"
      width="700px"
    >
      <el-form :model="experimentForm" label-width="120px">
        <el-form-item label="实验标题" required>
          <el-input v-model="experimentForm.title" placeholder="请输入实验标题" />
        </el-form-item>
        <el-form-item label="实验描述" required>
          <el-input
            v-model="experimentForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入实验描述"
          />
        </el-form-item>
        <el-form-item label="实验难度">
          <el-select v-model="experimentForm.difficulty" placeholder="请选择难度">
            <el-option label="简单" value="简单" />
            <el-option label="中等" value="中等" />
            <el-option label="困难" value="困难" />
          </el-select>
        </el-form-item>
        <el-form-item label="所需元件">
          <el-transfer
            v-model="experimentForm.requiredElements"
            :data="elementTransferData"
            :titles="['可选元件', '已选元件']"
            :props="{
              key: 'type',
              label: 'name'
            }"
          />
        </el-form-item>
        <el-form-item label="预期结果">
          <el-input
            v-model="experimentForm.expectedResult"
            type="textarea"
            :rows="2"
            placeholder="请输入预期实验结果"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="experimentDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveExperiment">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="gradeDialogVisible"
      title="评分"
      width="500px"
    >
      <el-form :model="gradeForm" label-width="100px">
        <el-form-item label="评分">
          <el-slider
            v-model="gradeForm.score"
            :min="0"
            :max="100"
            :step="5"
            show-input
          />
        </el-form-item>
        <el-form-item label="评语">
          <el-input
            v-model="gradeForm.comment"
            type="textarea"
            :rows="3"
            placeholder="请输入评语"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="gradeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitGrade">提交评分</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useStore } from 'vuex'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Plus, Edit, Warning, Delete, Search, View, EditPen, Picture, 
  Refresh, Check, RefreshRight 
} from '@element-plus/icons-vue'

export default {
  name: 'TeacherDashboard',
  components: {
    Plus, Edit, Warning, Delete, Search, View, EditPen, Picture,
    Refresh, Check, RefreshRight
  },
  setup() {
    const store = useStore()
    const activeTab = ref('experiments')
    const loadingElements = ref(false)

    const teacherExperiments = ref([])
    const submissions = ref([])
    const filteredSubmissions = ref([])
    const editableElements = ref([])
    const originalElementConfigs = ref([])

    const filterExperiment = ref(null)
    const filterStatus = ref(null)

    const experimentDialogVisible = ref(false)
    const isEditingExperiment = ref(false)
    const experimentForm = reactive({
      id: null,
      title: '',
      description: '',
      difficulty: '简单',
      requiredElements: [],
      expectedResult: ''
    })

    const gradeDialogVisible = ref(false)
    const currentSubmission = ref(null)
    const gradeForm = reactive({
      score: 80,
      comment: ''
    })

    const statistics = reactive({
      totalExperiments: 0,
      totalStudents: 0,
      totalSubmissions: 0,
      avgScore: 0
    })

    const elementTransferData = ref([
      { type: 'battery', name: '电池' },
      { type: 'resistor', name: '电阻' },
      { type: 'bulb', name: '灯泡' },
      { type: 'switch', name: '开关' },
      { type: 'wire', name: '导线' },
      { type: 'ammeter', name: '电流表' },
      { type: 'voltmeter', name: '电压表' }
    ])

    const getAuthHeaders = () => {
      const headers = {
        'Content-Type': 'application/json'
      }
      if (store.getters.token) {
        headers['Authorization'] = `Bearer ${store.getters.token}`
      }
      return headers
    }

    const loadElementConfig = async () => {
      loadingElements.value = true
      try {
        const response = await fetch('/api/teacher/elements', {
          headers: getAuthHeaders()
        })
        const result = await response.json()
        
        if (result.success) {
          editableElements.value = result.elements.map(elem => ({
            ...elem,
            saving: false
          }))
          originalElementConfigs.value = JSON.parse(JSON.stringify(editableElements.value))
        } else {
          loadDefaultElements()
        }
      } catch (error) {
        console.error('加载元件配置失败:', error)
        loadDefaultElements()
      } finally {
        loadingElements.value = false
      }
    }

    const loadDefaultElements = () => {
      editableElements.value = [
        { type: 'battery', name: '电池', icon: '🔋', defaultVoltage: 1.5, minVoltage: 0, maxVoltage: 12, pins: 2, saving: false },
        { type: 'resistor', name: '电阻', icon: '⚡', defaultResistance: 10, minResistance: 1, maxResistance: 1000, pins: 2, saving: false },
        { type: 'bulb', name: '灯泡', icon: '💡', defaultResistance: 20, minResistance: 5, maxResistance: 100, pins: 2, saving: false },
        { type: 'switch', name: '开关', icon: '🔘', pins: 2, saving: false },
        { type: 'wire', name: '导线', icon: '➖', pins: 2, saving: false },
        { type: 'ammeter', name: '电流表', icon: '📊', pins: 2, saving: false },
        { type: 'voltmeter', name: '电压表', icon: '📈', pins: 2, saving: false }
      ]
      originalElementConfigs.value = JSON.parse(JSON.stringify(editableElements.value))
    }

    const saveElementConfig = async (element) => {
      element.saving = true
      try {
        const updates = {}
        if (element.defaultVoltage !== undefined) {
          updates.defaultVoltage = element.defaultVoltage
        }
        if (element.defaultResistance !== undefined) {
          updates.defaultResistance = element.defaultResistance
        }
        if (element.pins !== undefined) {
          updates.pins = element.pins
        }
        if (element.minVoltage !== undefined) {
          updates.minVoltage = element.minVoltage
        }
        if (element.maxVoltage !== undefined) {
          updates.maxVoltage = element.maxVoltage
        }
        if (element.minResistance !== undefined) {
          updates.minResistance = element.minResistance
        }
        if (element.maxResistance !== undefined) {
          updates.maxResistance = element.maxResistance
        }

        const response = await fetch(`/api/teacher/elements/${element.type}`, {
          method: 'PUT',
          headers: getAuthHeaders(),
          body: JSON.stringify(updates)
        })

        const result = await response.json()

        if (result.success) {
          ElMessage.success(`${element.name} 参数已保存`)
          const origIndex = originalElementConfigs.value.findIndex(e => e.type === element.type)
          if (origIndex !== -1) {
            originalElementConfigs.value[origIndex] = JSON.parse(JSON.stringify(element))
          }
        } else {
          ElMessage.error(result.message || '保存失败')
        }
      } catch (error) {
        console.error('保存元件配置失败:', error)
        ElMessage.error('保存失败，请稍后重试')
      } finally {
        element.saving = false
      }
    }

    const resetElementConfig = (element) => {
      const original = originalElementConfigs.value.find(e => e.type === element.type)
      if (original) {
        Object.assign(element, JSON.parse(JSON.stringify(original)))
        ElMessage.info(`${element.name} 已重置`)
      }
    }

    const getDifficultyType = (difficulty) => {
      const types = {
        '简单': 'success',
        '中等': 'warning',
        '困难': 'danger'
      }
      return types[difficulty] || 'info'
    }

    const getStatusType = (status) => {
      const types = {
        draft: 'info',
        submitted: 'warning',
        graded: 'success'
      }
      return types[status] || 'info'
    }

    const getStatusText = (status) => {
      const texts = {
        draft: '草稿',
        submitted: '已提交',
        graded: '已评分'
      }
      return texts[status] || '未知'
    }

    const formatTime = (timestamp) => {
      if (!timestamp) return '-'
      const date = new Date(timestamp)
      return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    const loadData = () => {
      teacherExperiments.value = [
        { id: 'EXP001', title: '搭建串联电路', description: '将一个电池、两个电阻和一个灯泡串联起来', difficulty: '简单', submitCount: 25, isActive: true },
        { id: 'EXP002', title: '搭建并联电路', description: '将一个电池与两个并联的灯泡连接', difficulty: '中等', submitCount: 18, isActive: true },
        { id: 'EXP003', title: '探究欧姆定律', description: '使用电池、电阻、电流表和电压表探究电流与电压、电阻的关系', difficulty: '中等', submitCount: 12, isActive: false }
      ]

      submissions.value = [
        { id: 'SUB001', studentName: '张三', experimentName: '搭建串联电路', submitTime: Date.now() - 86400000, status: 'graded', score: 95 },
        { id: 'SUB002', studentName: '李四', experimentName: '搭建串联电路', submitTime: Date.now() - 72000000, status: 'submitted', score: null },
        { id: 'SUB003', studentName: '王五', experimentName: '搭建并联电路', submitTime: Date.now() - 3600000, status: 'draft', score: null },
        { id: 'SUB004', studentName: '赵六', experimentName: '探究欧姆定律', submitTime: Date.now() - 172800000, status: 'graded', score: 88 }
      ]
      filteredSubmissions.value = submissions.value

      statistics.totalExperiments = teacherExperiments.value.length
      statistics.totalStudents = 50
      statistics.totalSubmissions = submissions.value.length
      statistics.avgScore = 91.5
    }

    const addNewExperiment = () => {
      isEditingExperiment.value = false
      experimentForm.id = null
      experimentForm.title = ''
      experimentForm.description = ''
      experimentForm.difficulty = '简单'
      experimentForm.requiredElements = []
      experimentForm.expectedResult = ''
      experimentDialogVisible.value = true
    }

    const editExperiment = (experiment) => {
      isEditingExperiment.value = true
      experimentForm.id = experiment.id
      experimentForm.title = experiment.title
      experimentForm.description = experiment.description
      experimentForm.difficulty = experiment.difficulty
      experimentForm.requiredElements = []
      experimentForm.expectedResult = ''
      experimentDialogVisible.value = true
    }

    const saveExperiment = () => {
      if (!experimentForm.title || !experimentForm.description) {
        ElMessage.warning('请填写实验标题和描述')
        return
      }

      if (isEditingExperiment.value) {
        const index = teacherExperiments.value.findIndex(e => e.id === experimentForm.id)
        if (index !== -1) {
          teacherExperiments.value[index] = {
            ...teacherExperiments.value[index],
            title: experimentForm.title,
            description: experimentForm.description,
            difficulty: experimentForm.difficulty
          }
        }
        ElMessage.success('实验已更新')
      } else {
        const newExperiment = {
          id: `EXP${String(teacherExperiments.value.length + 1).padStart(3, '0')}`,
          title: experimentForm.title,
          description: experimentForm.description,
          difficulty: experimentForm.difficulty,
          submitCount: 0,
          isActive: true
        }
        teacherExperiments.value.unshift(newExperiment)
        ElMessage.success('实验已发布')
      }

      experimentDialogVisible.value = false
    }

    const toggleStatus = (experiment) => {
      experiment.isActive = !experiment.isActive
      ElMessage.success(experiment.isActive ? '实验已启用' : '实验已结束')
    }

    const deleteExperiment = (experiment) => {
      ElMessageBox.confirm(
        `确定要删除实验"${experiment.title}"吗？`,
        '确认删除',
        {
          confirmButtonText: '确定删除',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(() => {
        teacherExperiments.value = teacherExperiments.value.filter(e => e.id !== experiment.id)
        ElMessage.success('实验已删除')
      }).catch(() => {})
    }

    const applyFilter = () => {
      filteredSubmissions.value = submissions.value.filter(sub => {
        let match = true
        if (filterExperiment.value) {
          const exp = teacherExperiments.value.find(e => e.id === filterExperiment.value)
          if (exp) {
            match = match && sub.experimentName === exp.title
          }
        }
        if (filterStatus.value) {
          match = match && sub.status === filterStatus.value
        }
        return match
      })
    }

    const viewSubmission = (submission) => {
      ElMessage.info(`查看提交: ${submission.studentName} - ${submission.experimentName}`)
    }

    const gradeSubmission = (submission) => {
      currentSubmission.value = submission
      gradeForm.score = submission.score || 80
      gradeForm.comment = ''
      gradeDialogVisible.value = true
    }

    const submitGrade = () => {
      if (currentSubmission.value) {
        currentSubmission.value.score = gradeForm.score
        currentSubmission.value.status = 'graded'
        ElMessage.success('评分已提交')
        gradeDialogVisible.value = false
      }
    }

    const viewCircuit = (submission) => {
      ElMessage.info(`查看电路图: ${submission.studentName}`)
    }

    onMounted(() => {
      loadData()
      loadElementConfig()
    })

    return {
      activeTab,
      loadingElements,
      teacherExperiments,
      submissions,
      filteredSubmissions,
      editableElements,
      filterExperiment,
      filterStatus,
      experimentDialogVisible,
      isEditingExperiment,
      experimentForm,
      gradeDialogVisible,
      gradeForm,
      statistics,
      elementTransferData,
      getDifficultyType,
      getStatusType,
      getStatusText,
      formatTime,
      addNewExperiment,
      editExperiment,
      saveExperiment,
      toggleStatus,
      deleteExperiment,
      applyFilter,
      viewSubmission,
      gradeSubmission,
      submitGrade,
      viewCircuit,
      saveElementConfig,
      resetElementConfig,
      loadElementConfig
    }
  }
}
</script>

<style scoped>
.teacher-dashboard {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0;
  color: #303133;
}

.tab-content {
  padding: 20px 0;
}

.element-config-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding: 12px 20px;
  background: linear-gradient(135deg, #e3f2fd 0%, #f3e5f5 100%);
  border-radius: 8px;
  color: #667eea;
}

.text-gray {
  color: #909399;
}

.element-config-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  align-items: center;
}

.element-icon {
  font-size: 24px;
  margin-right: 10px;
}

.element-name {
  font-size: 16px;
  font-weight: bold;
}

.unit {
  margin-left: 10px;
  color: #606266;
}

.range-hint {
  margin-top: 6px;
  font-size: 12px;
  color: #909399;
}

.stat-card {
  cursor: pointer;
  transition: all 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
}

.stat-content {
  display: flex;
  align-items: center;
}

.stat-icon {
  font-size: 36px;
  margin-right: 20px;
}

.experiment-icon {
  color: #409eff;
}

.student-icon {
  color: #67c23a;
}

.submission-icon {
  color: #e6a23c;
}

.score-icon {
  color: #f56c6c;
}

.stat-info {
  display: flex;
  flex-direction: column;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.chart-placeholder {
  height: 300px;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
