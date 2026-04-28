<template>
  <div class="circuit-simulator">
    <el-row :gutter="20">
      <el-col :span="4">
        <div class="element-panel">
          <h3>元件库</h3>
          <el-alert
            v-if="isConnecting"
            title="正在连线"
            type="info"
            :closable="false"
            show-icon
            style="margin-bottom: 15px;"
          >
            <template #default>
              从引脚拖拽到另一个引脚连接导线
              <el-button type="text" size="small" @click="cancelConnection">
                取消连线
              </el-button>
            </template>
          </el-alert>
          <div class="element-list">
            <div
              v-for="element in elementLibrary"
              :key="element.type"
              class="element-item"
              draggable="true"
              @dragstart="onDragStart($event, element)"
            >
              <span class="element-icon">{{ element.icon }}</span>
              <div class="element-info">
                <span class="element-name">{{ element.name }}</span>
                <span class="element-desc" v-if="element.defaultVoltage">
                  默认: {{ element.defaultVoltage }}{{ element.unit }}
                </span>
                <span class="element-desc" v-else-if="element.defaultResistance">
                  默认: {{ element.defaultResistance }}{{ element.unit }}
                </span>
              </div>
            </div>
          </div>
          <div class="panel-tip">
            <el-icon><InfoFilled /></el-icon>
            <span>提示：拖拽元件到画布，从引脚拖拽到另一个引脚连接导线</span>
          </div>
        </div>
      </el-col>
      <el-col :span="16">
        <div class="workspace">
          <div class="workspace-toolbar">
            <el-button-group>
              <el-button type="primary" @click="runCircuit" :loading="isRunning">
                <el-icon><Cpu /></el-icon> 运行
              </el-button>
              <el-button type="warning" @click="stopCircuit" :disabled="!isRunning">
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
              <el-button @click="undoAction" :disabled="historyIndex <= 0">
                <el-icon><ArrowLeft /></el-icon> 撤销
              </el-button>
            </el-button-group>
            
            <div class="toolbar-status" v-if="isRunning">
              <el-tag type="success" effect="light">
                <el-icon><CircleCheck /></el-icon>
                电路运行中
              </el-tag>
              <span class="status-info">
                电流: {{ calculationResults?.totalCurrent?.toFixed(3) || 0 }} A
              </span>
            </div>
          </div>
          <div
            class="canvas-container"
            @dragover="onDragOver"
            @drop="onDrop"
            ref="canvasContainer"
            :class="{ 'connecting-mode': isConnecting }"
          >
            <canvas id="circuit-canvas" ref="canvasRef"></canvas>
            
            <div class="canvas-tip" v-if="circuitElements.length === 0 && !isConnecting">
              <el-icon><Upload /></el-icon>
              <p>从左侧拖拽元件到此处开始搭建电路</p>
            </div>
          </div>
        </div>
      </el-col>
      <el-col :span="4">
        <div class="properties-panel">
          <h3>元件属性</h3>
          <div v-if="selectedElement" class="element-properties">
            <div class="element-preview">
              <span class="preview-icon">{{ getElementIcon(selectedElement.type) }}</span>
              <div class="preview-info">
                <span class="preview-name">{{ selectedElement.name }}</span>
                <span class="preview-type">{{ selectedElement.type }}</span>
              </div>
            </div>
            
            <el-divider />
            
            <div class="property-item" v-if="selectedElement.voltage !== undefined">
              <label>电压 (V)</label>
              <el-input-number
                v-model="selectedElement.voltage"
                :min="0"
                :max="24"
                :step="0.5"
                :precision="1"
                @change="updateElementProperty"
                style="width: 100%;"
              />
              <el-slider
                v-model="selectedElement.voltage"
                :min="0"
                :max="24"
                :step="0.5"
                show-input
                @change="updateElementProperty"
              />
            </div>
            
            <div class="property-item" v-if="selectedElement.resistance !== undefined">
              <label>电阻 (Ω)</label>
              <el-input-number
                v-model="selectedElement.resistance"
                :min="0"
                :max="1000"
                :step="1"
                @change="updateElementProperty"
                style="width: 100%;"
              />
              <el-slider
                v-model="selectedElement.resistance"
                :min="0"
                :max="200"
                :step="5"
                show-input
                @change="updateElementProperty"
              />
            </div>
            
            <div class="property-item" v-if="selectedElement.isClosed !== undefined">
              <label>开关状态</label>
              <div class="switch-control">
                <el-switch
                  v-model="selectedElement.isClosed"
                  active-text="闭合"
                  inactive-text="断开"
                  @change="updateElementProperty"
                />
                <el-tag :type="selectedElement.isClosed ? 'success' : 'danger'">
                  {{ selectedElement.isClosed ? '电流可通过' : '电路断开' }}
                </el-tag>
              </div>
            </div>
            
            <el-divider v-if="isRunning && elementResult" />
            
            <div class="element-result" v-if="isRunning && elementResult">
              <h4>实时数据</h4>
              <div class="result-grid">
                <div class="result-item" v-if="elementResult.current !== undefined">
                  <span class="label">电流</span>
                  <span class="value highlight">{{ elementResult.current.toFixed(4) }} A</span>
                </div>
                <div class="result-item" v-if="elementResult.voltage !== undefined">
                  <span class="label">电压</span>
                  <span class="value highlight">{{ elementResult.voltage.toFixed(3) }} V</span>
                </div>
                <div class="result-item" v-if="elementResult.power !== undefined">
                  <span class="label">功率</span>
                  <span class="value">{{ elementResult.power.toFixed(4) }} W</span>
                </div>
              </div>
            </div>
            
            <el-divider />
            
            <el-button type="danger" text @click="deleteSelectedElement">
              <el-icon><Delete /></el-icon> 删除此元件
            </el-button>
          </div>
          <div v-else class="no-selection">
            <el-icon><Pointer /></el-icon>
            <p>点击画布中的元件查看属性</p>
          </div>

          <div class="calculation-results" v-if="calculationResults">
            <h3>计算结果</h3>
            <div v-if="calculationResults.validCircuit" class="results-content">
              <el-card shadow="hover" class="result-card">
                <div class="result-icon">⚡</div>
                <div class="result-info">
                  <div class="result-value">{{ calculationResults.totalCurrent?.toFixed(4) || 0 }}</div>
                  <div class="result-label">总电流 (A)</div>
                </div>
              </el-card>
              <el-card shadow="hover" class="result-card">
                <div class="result-icon">🔋</div>
                <div class="result-info">
                  <div class="result-value">{{ calculationResults.totalVoltage?.toFixed(2) || 0 }}</div>
                  <div class="result-label">总电压 (V)</div>
                </div>
              </el-card>
              <el-card shadow="hover" class="result-card">
                <div class="result-icon">🔌</div>
                <div class="result-info">
                  <div class="result-value">{{ calculationResults.totalResistance?.toFixed(2) || 0 }}</div>
                  <div class="result-label">总电阻 (Ω)</div>
                </div>
              </el-card>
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
      width="650px"
      :close-on-click-modal="false"
    >
      <el-form :model="reportForm" label-width="100px" :rules="reportRules" ref="reportFormRef">
        <el-form-item label="实验名称" prop="experimentName">
          <el-input v-model="reportForm.experimentName" placeholder="请输入实验名称" />
        </el-form-item>
        <el-form-item label="实验目的" prop="purpose">
          <el-input
            v-model="reportForm.purpose"
            type="textarea"
            :rows="2"
            placeholder="请输入实验目的"
          />
        </el-form-item>
        <el-form-item label="实验数据">
          <div class="data-preview">
            <el-descriptions :column="1" border size="small">
              <el-descriptions-item label="总电流">
                <span class="data-value">{{ reportForm.data.totalCurrent?.toFixed(4) || 0 }} A</span>
              </el-descriptions-item>
              <el-descriptions-item label="总电压">
                <span class="data-value">{{ reportForm.data.totalVoltage?.toFixed(2) || 0 }} V</span>
              </el-descriptions-item>
              <el-descriptions-item label="总电阻">
                <span class="data-value">{{ reportForm.data.totalResistance?.toFixed(2) || 0 }} Ω</span>
              </el-descriptions-item>
            </el-descriptions>
          </div>
          <el-input
            v-model="reportForm.dataText"
            type="textarea"
            :rows="2"
            placeholder="请补充记录实验数据（可选）"
            style="margin-top: 10px;"
          />
        </el-form-item>
        <el-form-item label="电路截图">
          <div class="screenshot-preview" v-if="reportForm.screenshot">
            <img :src="reportForm.screenshot" alt="电路截图" class="preview-img" />
            <el-button type="text" size="small" @click="retakeScreenshot">
              <el-icon><Refresh /></el-icon> 重新截图
            </el-button>
          </div>
          <el-button v-else @click="takeScreenshotForReport" type="primary">
            <el-icon><Camera /></el-icon> 截取当前电路
          </el-button>
        </el-form-item>
        <el-form-item label="实验结论" prop="conclusion">
          <el-input
            v-model="reportForm.conclusion"
            type="textarea"
            :rows="3"
            placeholder="请输入实验结论"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reportDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitReport" :loading="submitting">
          提交报告
        </el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="screenshotDialogVisible"
      title="电路截图预览"
      width="800px"
    >
      <div class="screenshot-dialog-content">
        <img :src="screenshotPreview" alt="电路截图" class="full-preview" />
      </div>
      <template #footer>
        <el-button @click="screenshotDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="downloadScreenshot">
          <el-icon><Download /></el-icon> 下载截图
        </el-button>
        <el-button type="success" @click="useScreenshotForReport" v-if="showUseButton">
          <el-icon><Check /></el-icon> 用于报告
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted, computed, watch, reactive } from 'vue'
import { useStore } from 'vuex'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Cpu, Stop, Delete, Camera, Document, ArrowLeft,
  InfoFilled, CircleCheck, Upload, Pointer,
  Refresh, Download, Check
} from '@element-plus/icons-vue'
import { fabric } from 'fabric'
import {
  initCanvas,
  addElementToCanvas,
  connectWires,
  runSimulation,
  updateCanvas,
  setConnectionCallbacks,
  takeScreenshot,
  downloadScreenshot as downloadCanvasScreenshot,
  clearCanvas,
  isConnectingMode,
  stopAnimation
} from '../utils/canvasHandler'

export default {
  name: 'CircuitSimulator',
  components: {
    Cpu, Stop, Delete, Camera, Document, ArrowLeft,
    InfoFilled, CircleCheck, Upload, Pointer,
    Refresh, Download, Check
  },
  setup() {
    const store = useStore()
    const canvasRef = ref(null)
    const canvasContainer = ref(null)
    const canvas = ref(null)
    const selectedElement = ref(null)
    const reportDialogVisible = ref(false)
    const reportFormRef = ref(null)
    const isRunning = ref(false)
    const submitting = ref(false)
    const screenshotDialogVisible = ref(false)
    const screenshotPreview = ref(null)
    const showUseButton = ref(false)
    const historyIndex = ref(-1)
    const history = ref([])

    const reportForm = reactive({
      experimentName: '',
      purpose: '',
      data: {},
      dataText: '',
      conclusion: '',
      screenshot: null
    })

    const reportRules = {
      experimentName: [
        { required: true, message: '请输入实验名称', trigger: 'blur' }
      ],
      conclusion: [
        { required: true, message: '请输入实验结论', trigger: 'blur' }
      ]
    }

    const elementLibrary = computed(() => store.getters.elementLibrary)
    const circuitElements = computed(() => store.getters.circuitElements)
    const circuitConnections = computed(() => store.getters.circuitConnections)
    const calculationResults = computed(() => store.getters.calculationResults)
    const isConnecting = computed(() => isConnectingMode())

    const elementResult = computed(() => {
      if (!selectedElement.value || !calculationResults.value?.elementResults) {
        return null
      }
      return calculationResults.value.elementResults[selectedElement.value.id]
    })

    let dragElement = null

    const getElementIcon = (type) => {
      const icons = {
        battery: '🔋',
        resistor: '⚡',
        bulb: '💡',
        switch: '🔘',
        wire: '➖',
        ammeter: '📊',
        voltmeter: '📈'
      }
      return icons[type] || '❓'
    }

    const saveToHistory = () => {
      const state = {
        elements: JSON.parse(JSON.stringify(circuitElements.value)),
        connections: JSON.parse(JSON.stringify(circuitConnections.value))
      }
      history.value = history.value.slice(0, historyIndex.value + 1)
      history.value.push(state)
      if (history.value.length > 50) {
        history.value.shift()
      } else {
        historyIndex.value++
      }
    }

    const undoAction = () => {
      if (historyIndex.value > 0) {
        historyIndex.value--
        const state = history.value[historyIndex.value]
        
        store.commit('CLEAR_CIRCUIT')
        
        state.elements.forEach(elem => {
          store.commit('ADD_CIRCUIT_ELEMENT', elem)
          addElementToCanvas(canvas.value, elem, handleElementSelect)
        })
        
        state.connections.forEach(conn => {
          store.commit('ADD_CONNECTION', conn)
          connectWires(canvas.value, conn)
        })
        
        ElMessage.info('已撤销')
      }
    }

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
      addElementToCanvas(canvas.value, newElement, handleElementSelect)
      
      saveToHistory()
      dragElement = null
    }

    const handleElementSelect = (element) => {
      selectedElement.value = element
    }

    const handleConnectionStart = (pinInfo) => {
      ElMessage.info(`从 ${pinInfo.pinLabel} 引脚开始连线，拖拽到目标引脚`)
    }

    const handleConnectionComplete = (connection) => {
      store.commit('ADD_CONNECTION', connection)
      connectWires(canvas.value, connection)
      ElMessage.success('导线连接成功')
      saveToHistory()
    }

    const handleConnectionCancel = () => {
      ElMessage.info('已取消连线')
    }

    const cancelConnection = () => {
      handleConnectionCancel()
    }

    const updateElementProperty = () => {
      if (selectedElement.value) {
        store.commit('UPDATE_CIRCUIT_ELEMENT', {
          id: selectedElement.value.id,
          updates: { ...selectedElement.value }
        })
        if (isRunning.value) {
          updateCanvas(canvas.value, calculationResults.value)
        }
      }
    }

    const deleteSelectedElement = () => {
      if (!selectedElement.value) return
      
      ElMessageBox.confirm(
        `确定要删除 ${selectedElement.value.name} 吗？`,
        '确认删除',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(() => {
        store.commit('REMOVE_CIRCUIT_ELEMENT', selectedElement.value.id)
        
        if (canvas.value) {
          const objects = canvas.value.getObjects()
          for (const obj of objects) {
            if (obj.elementData && obj.elementData.id === selectedElement.value.id) {
              canvas.value.remove(obj)
              break
            }
          }
          canvas.value.renderAll()
        }
        
        selectedElement.value = null
        saveToHistory()
        ElMessage.success('元件已删除')
      }).catch(() => {})
    }

    const runCircuit = async () => {
      if (circuitElements.value.length === 0) {
        ElMessage.warning('请先添加元件到画布')
        return
      }

      try {
        isRunning.value = true
        const result = await store.dispatch('submitCircuitForAnalysis')
        
        if (result.validCircuit) {
          ElMessage.success('电路运行成功！')
          runSimulation(canvas.value, result)
        } else {
          ElMessage.error(result.error || '电路无效')
          isRunning.value = false
        }
      } catch (error) {
        ElMessage.error('电路分析失败')
        isRunning.value = false
      }
    }

    const stopCircuit = () => {
      isRunning.value = false
      store.commit('SET_CALCULATION_RESULTS', null)
      if (canvas.value) {
        stopAnimation()
        updateCanvas(canvas.value, null)
      }
      ElMessage.info('电路已停止')
    }

    const clearCircuit = () => {
      if (circuitElements.value.length === 0 && circuitConnections.value.length === 0) {
        ElMessage.info('画布已经是空的')
        return
      }
      
      ElMessageBox.confirm('确定要清空所有元件和连接吗？', '确认清空', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        isRunning.value = false
        store.commit('CLEAR_CIRCUIT')
        selectedElement.value = null
        if (canvas.value) {
          clearCanvas(canvas.value)
          initCanvas(canvas.value, canvasContainer.value)
        }
        saveToHistory()
        ElMessage.success('画布已清空')
      }).catch(() => {})
    }

    const saveScreenshot = () => {
      if (!canvas.value) return
      
      const dataURL = takeScreenshot(canvas.value, {
        scale: 2,
        quality: 0.95
      })
      
      if (dataURL) {
        screenshotPreview.value = dataURL
        showUseButton.value = false
        screenshotDialogVisible.value = true
      }
    }

    const takeScreenshotForReport = () => {
      if (!canvas.value) return
      
      const dataURL = takeScreenshot(canvas.value, {
        scale: 2,
        quality: 0.95
      })
      
      if (dataURL) {
        screenshotPreview.value = dataURL
        reportForm.screenshot = dataURL
        ElMessage.success('截图已保存')
      }
    }

    const retakeScreenshot = () => {
      takeScreenshotForReport()
    }

    const downloadScreenshot = () => {
      if (screenshotPreview.value) {
        const filename = `circuit_${new Date().toISOString().slice(0, 10)}_${Date.now()}.png`
        downloadCanvasScreenshot(screenshotPreview.value, filename)
        ElMessage.success('截图已下载')
      }
    }

    const useScreenshotForReport = () => {
      if (screenshotPreview.value) {
        reportForm.screenshot = screenshotPreview.value
        screenshotDialogVisible.value = false
        ElMessage.success('截图已用于报告')
      }
    }

    const openReportDialog = () => {
      reportForm.experimentName = ''
      reportForm.purpose = ''
      reportForm.dataText = ''
      reportForm.conclusion = ''
      reportForm.screenshot = null
      
      if (calculationResults.value) {
        reportForm.data = {
          totalCurrent: calculationResults.value.totalCurrent,
          totalVoltage: calculationResults.value.totalVoltage,
          totalResistance: calculationResults.value.totalResistance
        }
        reportForm.dataText = `自动记录数据：
总电流: ${calculationResults.value.totalCurrent?.toFixed(4) || 0} A
总电压: ${calculationResults.value.totalVoltage?.toFixed(2) || 0} V
总电阻: ${calculationResults.value.totalResistance?.toFixed(2) || 0} Ω`
      }
      
      reportDialogVisible.value = true
    }

    const submitReport = async () => {
      if (!reportFormRef.value) return
      
      await reportFormRef.value.validate((valid) => {
        if (valid) {
          submitting.value = true
          
          setTimeout(() => {
            submitting.value = false
            ElMessage.success('实验报告提交成功！')
            reportDialogVisible.value = false
          }, 1000)
        }
      })
    }

    watch(circuitElements, (newElements) => {
      if (canvas.value && !isRunning.value) {
        updateCanvas(canvas.value, null)
      }
    }, { deep: true })

    watch(circuitConnections, (newConnections) => {
      if (canvas.value && !isRunning.value) {
        updateCanvas(canvas.value, null)
      }
    }, { deep: true })

    onMounted(() => {
      if (canvasRef.value && canvasContainer.value) {
        canvas.value = new fabric.Canvas(canvasRef.value)
        initCanvas(canvas.value, canvasContainer.value)
        
        setConnectionCallbacks({
          onStart: handleConnectionStart,
          onComplete: handleConnectionComplete,
          onCancel: handleConnectionCancel
        })
      }
      
      saveToHistory()
    })

    return {
      canvasRef,
      canvasContainer,
      selectedElement,
      reportDialogVisible,
      reportFormRef,
      reportForm,
      reportRules,
      isRunning,
      submitting,
      screenshotDialogVisible,
      screenshotPreview,
      showUseButton,
      historyIndex,
      elementLibrary,
      calculationResults,
      isConnecting,
      elementResult,
      getElementIcon,
      onDragStart,
      onDragOver,
      onDrop,
      handleElementSelect,
      cancelConnection,
      updateElementProperty,
      deleteSelectedElement,
      runCircuit,
      stopCircuit,
      clearCircuit,
      saveScreenshot,
      takeScreenshotForReport,
      retakeScreenshot,
      downloadScreenshot,
      useScreenshotForReport,
      openReportDialog,
      submitReport,
      undoAction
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
  display: flex;
  flex-direction: column;
}

.element-panel h3 {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 16px;
  border-bottom: 2px solid #409eff;
  padding-bottom: 10px;
}

.element-list {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
  overflow-y: auto;
  padding-right: 5px;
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
  transform: translateX(3px);
}

.element-item:active {
  cursor: grabbing;
}

.element-icon {
  font-size: 28px;
  margin-right: 12px;
}

.element-info {
  display: flex;
  flex-direction: column;
}

.element-name {
  font-size: 14px;
  color: #303133;
  font-weight: 600;
}

.element-desc {
  font-size: 11px;
  color: #909399;
  margin-top: 2px;
}

.panel-tip {
  margin-top: 15px;
  padding: 10px;
  background: #fdf6ec;
  border-radius: 6px;
  display: flex;
  align-items: flex-start;
  gap: 8px;
  font-size: 12px;
  color: #e6a23c;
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
  gap: 10px;
}

.toolbar-status {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 15px;
}

.status-info {
  font-size: 14px;
  color: #606266;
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

.canvas-container.connecting-mode {
  cursor: crosshair;
}

.canvas-tip {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
  color: #909399;
  pointer-events: none;
}

.canvas-tip .el-icon {
  font-size: 48px;
  margin-bottom: 15px;
}

.canvas-tip p {
  font-size: 14px;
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

.element-preview {
  display: flex;
  align-items: center;
  padding: 10px;
  background: #f5f7fa;
  border-radius: 6px;
}

.preview-icon {
  font-size: 32px;
  margin-right: 12px;
}

.preview-info {
  display: flex;
  flex-direction: column;
}

.preview-name {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

.preview-type {
  font-size: 11px;
  color: #909399;
}

.element-properties {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.property-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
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

.switch-control {
  display: flex;
  align-items: center;
  gap: 10px;
}

.element-result {
  padding: 10px;
  background: #f0f9eb;
  border-radius: 6px;
}

.element-result h4 {
  margin: 0 0 10px 0;
  font-size: 13px;
  color: #67c23a;
}

.result-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.result-grid .result-item {
  display: flex;
  flex-direction: column;
  padding: 8px;
  background: white;
  border-radius: 4px;
}

.result-grid .label {
  font-size: 11px;
  color: #909399;
}

.result-grid .value {
  font-size: 13px;
  font-weight: 600;
  color: #303133;
}

.result-grid .value.highlight {
  color: #67c23a;
}

.no-selection {
  text-align: center;
  color: #909399;
  padding: 40px 20px;
  font-size: 14px;
}

.no-selection .el-icon {
  font-size: 36px;
  margin-bottom: 10px;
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

.result-card {
  cursor: pointer;
  transition: all 0.3s;
}

.result-card:hover {
  transform: translateY(-2px);
}

.result-card .el-card__body {
  padding: 12px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.result-icon {
  font-size: 28px;
}

.result-info {
  display: flex;
  flex-direction: column;
}

.result-value {
  font-size: 18px;
  font-weight: bold;
  color: #409eff;
}

.result-label {
  font-size: 11px;
  color: #909399;
}

.error-message {
  margin-top: 10px;
}

.data-preview {
  margin-bottom: 10px;
}

.data-value {
  font-weight: 600;
  color: #409eff;
}

.screenshot-preview {
  padding: 10px;
  background: #f5f7fa;
  border-radius: 6px;
  text-align: center;
}

.preview-img {
  max-width: 100%;
  max-height: 200px;
  border-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.screenshot-dialog-content {
  text-align: center;
  padding: 10px;
}

.full-preview {
  max-width: 100%;
  max-height: 500px;
  border-radius: 8px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}
</style>
