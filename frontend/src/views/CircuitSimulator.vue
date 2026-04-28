<template>
  <div class="circuit-simulator">
    <el-row :gutter="20">
      <el-col :span="4">
        <div class="element-panel">
          <h3>元件库</h3>
          <div class="element-list">
            <div
              v-for="element in elementLibrary"
              :key="element.type"
              class="element-item"
              draggable="true"
              @dragstart="onDragStart($event, element)"
            >
              <span class="element-icon">{{ element.icon }}</span>
              <span class="element-name">{{ element.name }}</span>
            </div>
          </div>
        </div>
      </el-col>
      <el-col :span="16">
        <div class="workspace">
          <div class="workspace-toolbar">
            <el-button-group>
              <el-button type="primary" @click="runCircuit">
                <el-icon><Cpu /></el-icon> 运行
              </el-button>
              <el-button type="warning" @click="stopCircuit">
                <el-icon><Stop /></el-icon> 停止
              </el-button>
              <el-button type="danger" @click="clearCircuit">
                <el-icon><Delete /></el-icon> 清空
              </el-button>
            </el-button-group>
            <el-button-group style="margin-left: 20px;">
              <el-button @click="saveScreenshot">
                <el-icon><Camera /></el-icon> 截图
              </el-button>
              <el-button @click="openReportDialog">
                <el-icon><Document /></el-icon> 提交报告
              </el-button>
            </el-button-group>
          </div>
          <div
            class="canvas-container"
            @dragover="onDragOver"
            @drop="onDrop"
            ref="canvasContainer"
          >
            <canvas id="circuit-canvas" ref="canvasRef"></canvas>
          </div>
        </div>
      </el-col>
      <el-col :span="4">
        <div class="properties-panel">
          <h3>元件属性</h3>
          <div v-if="selectedElement" class="element-properties">
            <div class="property-item">
              <label>类型:</label>
              <span>{{ selectedElement.type }}</span>
            </div>
            <div class="property-item" v-if="selectedElement.voltage !== undefined">
              <label>电压:</label>
              <el-input-number
                v-model="selectedElement.voltage"
                :min="0"
                :step="0.5"
                @change="updateElementProperty"
              />
              <span class="unit">V</span>
            </div>
            <div class="property-item" v-if="selectedElement.resistance !== undefined">
              <label>电阻:</label>
              <el-input-number
                v-model="selectedElement.resistance"
                :min="0"
                :step="1"
                @change="updateElementProperty"
              />
              <span class="unit">Ω</span>
            </div>
            <div class="property-item" v-if="selectedElement.isClosed !== undefined">
              <label>开关状态:</label>
              <el-switch
                v-model="selectedElement.isClosed"
                active-text="闭合"
                inactive-text="断开"
                @change="updateElementProperty"
              />
            </div>
          </div>
          <div v-else class="no-selection">
            请选择一个元件查看属性
          </div>

          <div class="calculation-results" v-if="calculationResults">
            <h3>计算结果</h3>
            <div v-if="calculationResults.validCircuit" class="results-content">
              <div class="result-item">
                <span class="label">总电流:</span>
                <span class="value">{{ calculationResults.totalCurrent?.toFixed(3) || 0 }} A</span>
              </div>
              <div class="result-item">
                <span class="label">总电压:</span>
                <span class="value">{{ calculationResults.totalVoltage?.toFixed(2) || 0 }} V</span>
              </div>
              <div class="result-item">
                <span class="label">总电阻:</span>
                <span class="value">{{ calculationResults.totalResistance?.toFixed(2) || 0 }} Ω</span>
              </div>
            </div>
            <div v-else class="error-message">
              <el-alert
                :title="calculationResults.error || '电路无效'"
                type="error"
                :closable="false"
                show-icon
              />
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <el-dialog
      v-model="reportDialogVisible"
      title="提交实验报告"
      width="600px"
    >
      <el-form :model="reportForm" label-width="100px">
        <el-form-item label="实验名称">
          <el-input v-model="reportForm.experimentName" placeholder="请输入实验名称" />
        </el-form-item>
        <el-form-item label="实验目的">
          <el-input
            v-model="reportForm.purpose"
            type="textarea"
            :rows="2"
            placeholder="请输入实验目的"
          />
        </el-form-item>
        <el-form-item label="实验数据">
          <el-input
            v-model="reportForm.data"
            type="textarea"
            :rows="3"
            placeholder="请记录实验数据"
          />
        </el-form-item>
        <el-form-item label="实验结论">
          <el-input
            v-model="reportForm.conclusion"
            type="textarea"
            :rows="2"
            placeholder="请输入实验结论"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reportDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitReport">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted, computed, watch } from 'vue'
import { useStore } from 'vuex'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Cpu, Stop, Delete, Camera, Document } from '@element-plus/icons-vue'
import { fabric } from 'fabric'
import { initCanvas, addElementToCanvas, connectWires, runSimulation, updateCanvas } from '../utils/canvasHandler'

export default {
  name: 'CircuitSimulator',
  components: {
    Cpu, Stop, Delete, Camera, Document
  },
  setup() {
    const store = useStore()
    const canvasRef = ref(null)
    const canvasContainer = ref(null)
    const canvas = ref(null)
    const selectedElement = ref(null)
    const reportDialogVisible = ref(false)
    const reportForm = ref({
      experimentName: '',
      purpose: '',
      data: '',
      conclusion: ''
    })

    const elementLibrary = computed(() => store.getters.elementLibrary)
    const circuitElements = computed(() => store.getters.circuitElements)
    const circuitConnections = computed(() => store.getters.circuitConnections)
    const calculationResults = computed(() => store.getters.calculationResults)

    let dragElement = null
    let connectionStart = null
    let isSimulating = false

    const onDragStart = (event, element) => {
      dragElement = element
      event.dataTransfer.effectAllowed = 'copy'
      event.dataTransfer.setData('text/plain', element.type)
    }

    const onDragOver = (event) => {
      event.preventDefault()
      event.dataTransfer.dropEffect = 'copy'
    }

    const onDrop = (event) => {
      event.preventDefault()
      if (!dragElement || !canvas.value) return

      const rect = canvasContainer.value.getBoundingClientRect()
      const x = event.clientX - rect.left
      const y = event.clientY - rect.top

      const newElement = {
        id: `element_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
        type: dragElement.type,
        name: dragElement.name,
        x: x,
        y: y,
        rotation: 0
      }

      if (dragElement.defaultVoltage !== undefined) {
        newElement.voltage = dragElement.defaultVoltage
      }
      if (dragElement.defaultResistance !== undefined) {
        newElement.resistance = dragElement.defaultResistance
      }
      if (dragElement.resistance !== undefined) {
        newElement.resistance = dragElement.resistance
      }
      if (dragElement.isClosed !== undefined) {
        newElement.isClosed = dragElement.isClosed
      }

      store.commit('ADD_CIRCUIT_ELEMENT', newElement)
      addElementToCanvas(canvas.value, newElement, handleElementSelect, handlePinClick)

      dragElement = null
    }

    const handleElementSelect = (element) => {
      selectedElement.value = element
    }

    const handlePinClick = (pinInfo) => {
      if (!connectionStart) {
        connectionStart = pinInfo
        ElMessage.info('已选择起点，请点击另一个引脚连接导线')
      } else {
        if (connectionStart.elementId !== pinInfo.elementId) {
          const connection = {
            id: `connection_${Date.now()}`,
            from: connectionStart,
            to: pinInfo
          }
          store.commit('ADD_CONNECTION', connection)
          connectWires(canvas.value, connection)
          ElMessage.success('导线连接成功')
        } else {
          ElMessage.warning('不能连接同一个元件的引脚')
        }
        connectionStart = null
      }
    }

    const updateElementProperty = () => {
      if (selectedElement.value) {
        store.commit('UPDATE_CIRCUIT_ELEMENT', {
          id: selectedElement.value.id,
          updates: { ...selectedElement.value }
        })
        if (isSimulating) {
          updateCanvas(canvas.value, store.getters.calculationResults)
        }
      }
    }

    const runCircuit = async () => {
      if (circuitElements.value.length === 0) {
        ElMessage.warning('请先添加元件到画布')
        return
      }

      try {
        isSimulating = true
        const result = await store.dispatch('submitCircuitForAnalysis')
        
        if (result.validCircuit) {
          ElMessage.success('电路运行成功！')
          runSimulation(canvas.value, result)
        } else {
          ElMessage.error(result.error || '电路无效')
        }
      } catch (error) {
        ElMessage.error('电路分析失败')
        isSimulating = false
      }
    }

    const stopCircuit = () => {
      isSimulating = false
      store.commit('SET_CALCULATION_RESULTS', null)
      if (canvas.value) {
        updateCanvas(canvas.value, null)
      }
      ElMessage.info('电路已停止')
    }

    const clearCircuit = () => {
      ElMessageBox.confirm('确定要清空所有元件和连接吗？', '确认清空', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        isSimulating = false
        store.commit('CLEAR_CIRCUIT')
        selectedElement.value = null
        if (canvas.value) {
          canvas.value.clear()
          initCanvas(canvas.value, canvasContainer.value)
        }
        ElMessage.success('画布已清空')
      }).catch(() => {})
    }

    const saveScreenshot = () => {
      if (!canvas.value) return
      
      const dataURL = canvas.value.toDataURL({
        format: 'png',
        quality: 0.8
      })
      
      const link = document.createElement('a')
      link.download = `circuit_${Date.now()}.png`
      link.href = dataURL
      link.click()
      
      ElMessage.success('截图已保存')
    }

    const openReportDialog = () => {
      reportForm.value = {
        experimentName: '',
        purpose: '',
        data: '',
        conclusion: ''
      }
      if (calculationResults.value) {
        reportForm.value.data = `总电流: ${calculationResults.value.totalCurrent?.toFixed(3) || 0} A\n` +
                                  `总电压: ${calculationResults.value.totalVoltage?.toFixed(2) || 0} V\n` +
                                  `总电阻: ${calculationResults.value.totalResistance?.toFixed(2) || 0} Ω`
      }
      reportDialogVisible.value = true
    }

    const submitReport = async () => {
      if (!reportForm.value.experimentName) {
        ElMessage.warning('请输入实验名称')
        return
      }

      try {
        await store.dispatch('saveExperimentReport', reportForm.value)
        ElMessage.success('实验报告提交成功！')
        reportDialogVisible.value = false
      } catch (error) {
        ElMessage.error('提交失败，请重试')
      }
    }

    watch(circuitElements, (newElements) => {
      if (canvas.value && !isSimulating) {
        updateCanvas(canvas.value, null)
      }
    }, { deep: true })

    watch(circuitConnections, (newConnections) => {
      if (canvas.value && !isSimulating) {
        updateCanvas(canvas.value, null)
      }
    }, { deep: true })

    onMounted(() => {
      if (canvasRef.value && canvasContainer.value) {
        canvas.value = new fabric.Canvas(canvasRef.value)
        initCanvas(canvas.value, canvasContainer.value)
      }
    })

    return {
      canvasRef,
      canvasContainer,
      selectedElement,
      reportDialogVisible,
      reportForm,
      elementLibrary,
      calculationResults,
      onDragStart,
      onDragOver,
      onDrop,
      updateElementProperty,
      runCircuit,
      stopCircuit,
      clearCircuit,
      saveScreenshot,
      openReportDialog,
      submitReport
    }
  }
}
</script>

<style scoped>
.circuit-simulator {
  height: 100%;
}

.element-panel {
  background: white;
  border-radius: 8px;
  padding: 15px;
  height: calc(100vh - 120px);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.element-panel h3 {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 16px;
  border-bottom: 2px solid #409eff;
  padding-bottom: 10px;
}

.element-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.element-item {
  display: flex;
  align-items: center;
  padding: 12px 15px;
  background: #f5f7fa;
  border-radius: 6px;
  cursor: grab;
  transition: all 0.3s;
  border: 2px solid transparent;
}

.element-item:hover {
  background: #ecf5ff;
  border-color: #409eff;
  transform: translateX(5px);
}

.element-item:active {
  cursor: grabbing;
}

.element-icon {
  font-size: 24px;
  margin-right: 12px;
}

.element-name {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}

.workspace {
  background: white;
  border-radius: 8px;
  height: calc(100vh - 120px);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
}

.workspace-toolbar {
  padding: 15px;
  border-bottom: 1px solid #ebeef5;
  display: flex;
  align-items: center;
}

.canvas-container {
  flex: 1;
  position: relative;
  overflow: hidden;
  background: repeating-linear-gradient(
    0deg,
    #fafafa,
    #fafafa 24px,
    #e8e8e8 24px,
    #e8e8e8 25px
  ),
  repeating-linear-gradient(
    90deg,
    #fafafa,
    #fafafa 24px,
    #e8e8e8 24px,
    #e8e8e8 25px
  );
}

#circuit-canvas {
  position: absolute;
  top: 0;
  left: 0;
}

.properties-panel {
  background: white;
  border-radius: 8px;
  padding: 15px;
  height: calc(100vh - 120px);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  overflow-y: auto;
}

.properties-panel h3 {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 16px;
  border-bottom: 2px solid #409eff;
  padding-bottom: 10px;
}

.element-properties {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.property-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.property-item label {
  font-size: 13px;
  color: #606266;
  font-weight: 500;
}

.property-item .unit {
  margin-left: 5px;
  color: #606266;
  font-size: 13px;
}

.no-selection {
  text-align: center;
  color: #909399;
  padding: 40px 20px;
  font-size: 14px;
}

.calculation-results {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #ebeef5;
}

.results-content {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.result-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  background: #f5f7fa;
  border-radius: 6px;
}

.result-item .label {
  color: #606266;
  font-size: 13px;
}

.result-item .value {
  color: #303133;
  font-size: 14px;
  font-weight: 600;
}

.error-message {
  margin-top: 10px;
}
</style>
