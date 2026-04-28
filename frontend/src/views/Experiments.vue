<template>
  <div class="experiments-page">
    <el-row :gutter="20">
      <el-col :span="24">
        <div class="page-header">
          <h2>实验任务列表</h2>
          <el-button type="primary" @click="refreshExperiments">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="8" v-for="experiment in experiments" :key="experiment.id">
        <el-card class="experiment-card" shadow="hover">
          <template #header>
            <div class="card-header">
              <span class="experiment-title">{{ experiment.title }}</span>
              <el-tag :type="getDifficultyType(experiment.difficulty)">
                {{ experiment.difficulty }}
              </el-tag>
            </div>
          </template>
          
          <div class="experiment-content">
            <p class="description">{{ experiment.description }}</p>
            
            <el-divider />
            
            <div class="required-elements">
              <span class="label">所需元件：</span>
              <div class="elements">
                <el-tag
                  v-for="(element, index) in experiment.requiredElements"
                  :key="index"
                  size="small"
                  style="margin: 2px;"
                >
                  {{ getElementName(element) }}
                </el-tag>
              </div>
            </div>
            
            <el-divider />
            
            <div class="expected-result">
              <span class="label">预期结果：</span>
              <p class="result-text">{{ experiment.expectedResult }}</p>
            </div>
          </div>
          
          <template #footer>
            <div class="card-footer">
              <el-button type="primary" @click="startExperiment(experiment)">
                <el-icon><VideoPlay /></el-icon> 开始实验
              </el-button>
              <el-button @click="viewDetails(experiment)">
                <el-icon><View /></el-icon> 详情
              </el-button>
            </div>
          </template>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog
      v-model="detailDialogVisible"
      :title="selectedExperiment?.title"
      width="700px"
    >
      <div v-if="selectedExperiment" class="experiment-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="实验难度">
            <el-tag :type="getDifficultyType(selectedExperiment.difficulty)">
              {{ selectedExperiment.difficulty }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="元件数量">
            {{ selectedExperiment.requiredElements?.length || 0 }} 个
          </el-descriptions-item>
        </el-descriptions>
        
        <el-divider content-position="left">实验描述</el-divider>
        <p class="detail-description">{{ selectedExperiment.description }}</p>
        
        <el-divider content-position="left">所需元件</el-divider>
        <div class="detail-elements">
          <el-tag
            v-for="(element, index) in selectedExperiment.requiredElements"
            :key="index"
            size="medium"
            style="margin: 4px;"
          >
            {{ getElementName(element) }}
          </el-tag>
        </div>
        
        <el-divider content-position="left">预期结果</el-divider>
        <p class="detail-result">{{ selectedExperiment.expectedResult }}</p>
        
        <el-divider content-position="left">实验提示</el-divider>
        <el-alert
          title="操作提示"
          type="info"
          :closable="false"
          show-icon
        >
          <template #default>
            <ul>
              <li>从左侧元件库拖拽元件到画布</li>
              <li>点击元件的引脚可以连接导线</li>
              <li>点击"运行"按钮验证电路</li>
              <li>确保电路形成闭合回路</li>
            </ul>
          </template>
        </el-alert>
      </div>
      
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
        <el-button type="primary" @click="startExperiment(selectedExperiment)">
          开始实验
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Refresh, VideoPlay, View } from '@element-plus/icons-vue'

export default {
  name: 'Experiments',
  components: {
    Refresh, VideoPlay, View
  },
  setup() {
    const store = useStore()
    const router = useRouter()

    const experiments = ref([])
    const detailDialogVisible = ref(false)
    const selectedExperiment = ref(null)

    const elementNames = {
      battery: '电池',
      resistor: '电阻',
      bulb: '灯泡',
      switch: '开关',
      wire: '导线',
      ammeter: '电流表',
      voltmeter: '电压表'
    }

    const getElementName = (type) => {
      return elementNames[type] || type
    }

    const getDifficultyType = (difficulty) => {
      const types = {
        '简单': 'success',
        '中等': 'warning',
        '困难': 'danger'
      }
      return types[difficulty] || 'info'
    }

    const loadExperiments = () => {
      experiments.value = store.getters.experiments || []
    }

    const refreshExperiments = () => {
      loadExperiments()
      ElMessage.success('实验列表已刷新')
    }

    const startExperiment = (experiment) => {
      store.commit('SET_CURRENT_EXPERIMENT', experiment)
      ElMessage.info(`正在进入实验：${experiment.title}`)
      router.push('/')
    }

    const viewDetails = (experiment) => {
      selectedExperiment.value = experiment
      detailDialogVisible.value = true
    }

    onMounted(() => {
      loadExperiments()
    })

    return {
      experiments,
      detailDialogVisible,
      selectedExperiment,
      getElementName,
      getDifficultyType,
      refreshExperiments,
      startExperiment,
      viewDetails
    }
  }
}
</script>

<style scoped>
.experiments-page {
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

.experiment-card {
  margin-bottom: 20px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.experiment-title {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
}

.experiment-content {
  flex: 1;
}

.description {
  color: #606266;
  line-height: 1.6;
  margin: 0;
}

.required-elements {
  margin-bottom: 10px;
}

.required-elements .label {
  font-weight: 500;
  color: #303133;
  display: block;
  margin-bottom: 8px;
}

.elements {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.expected-result .label {
  font-weight: 500;
  color: #303133;
  display: block;
  margin-bottom: 8px;
}

.result-text {
  color: #606266;
  line-height: 1.6;
  margin: 0;
  font-style: italic;
}

.card-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.experiment-detail {
  padding: 10px;
}

.detail-description,
.detail-result {
  color: #606266;
  line-height: 1.8;
  margin: 0;
}

.detail-elements {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.detail-result {
  font-style: italic;
}
</style>
