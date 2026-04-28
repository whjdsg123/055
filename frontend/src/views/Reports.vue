<template>
  <div class="reports-page">
    <el-row :gutter="20">
      <el-col :span="24">
        <div class="page-header">
          <h2>实验报告管理</h2>
          <el-button type="primary" @click="loadReports">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="20" v-if="reports.length > 0">
      <el-col :span="24">
        <el-table :data="reports" style="width: 100%" border>
          <el-table-column prop="id" label="报告编号" width="120" />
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
          <el-table-column label="操作" fixed="right" width="200">
            <template #default="scope">
              <el-button type="primary" link @click="viewReport(scope.row)">
                <el-icon><View /></el-icon> 查看
              </el-button>
              <el-button
                type="warning"
                link
                @click="editReport(scope.row)"
                :disabled="scope.row.status === 'graded'"
              >
                <el-icon><Edit /></el-icon> 编辑
              </el-button>
              <el-button
                type="danger"
                link
                @click="deleteReport(scope.row)"
                :disabled="scope.row.status === 'graded'"
              >
                <el-icon><Delete /></el-icon> 删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-col>
    </el-row>

    <el-row v-else>
      <el-col :span="24">
        <el-empty description="暂无实验报告">
          <el-button type="primary" @click="goToExperiment">
            去做实验
          </el-button>
        </el-empty>
      </el-col>
    </el-row>

    <el-dialog
      v-model="viewDialogVisible"
      title="实验报告详情"
      width="800px"
      :fullscreen="isFullscreen"
    >
      <div v-if="currentReport" class="report-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="报告编号">
            {{ currentReport.id }}
          </el-descriptions-item>
          <el-descriptions-item label="提交时间">
            {{ formatTime(currentReport.submitTime) }}
          </el-descriptions-item>
          <el-descriptions-item label="实验名称">
            {{ currentReport.experimentName }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(currentReport.status)">
              {{ getStatusText(currentReport.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="评分" v-if="currentReport.score !== undefined">
            <span class="score-text">{{ currentReport.score }} 分</span>
          </el-descriptions-item>
        </el-descriptions>

        <el-divider content-position="left">实验目的</el-divider>
        <div class="report-content">
          {{ currentReport.purpose || '未填写' }}
        </div>

        <el-divider content-position="left">实验数据</el-divider>
        <div class="report-content">
          <pre>{{ currentReport.data || '未填写' }}</pre>
        </div>

        <el-divider content-position="left">实验结论</el-divider>
        <div class="report-content">
          {{ currentReport.conclusion || '未填写' }}
        </div>

        <el-divider content-position="left" v-if="currentReport.circuitData">电路数据</el-divider>
        <div v-if="currentReport.circuitData" class="circuit-data">
          <el-alert
            title="电路计算结果"
            type="info"
            :closable="false"
            show-icon
            v-if="currentReport.circuitData.results"
          >
            <template #default>
              <ul>
                <li>总电流: {{ currentReport.circuitData.results.totalCurrent?.toFixed(3) || 0 }} A</li>
                <li>总电压: {{ currentReport.circuitData.results.totalVoltage?.toFixed(2) || 0 }} V</li>
                <li>总电阻: {{ currentReport.circuitData.results.totalResistance?.toFixed(2) || 0 }} Ω</li>
              </ul>
            </template>
          </el-alert>
          
          <p class="element-count">
            元件数量: {{ currentReport.circuitData.elements?.length || 0 }} 个
          </p>
        </div>

        <el-divider content-position="left" v-if="currentReport.teacherComment">教师评语</el-divider>
        <div v-if="currentReport.teacherComment" class="teacher-comment">
          <el-alert
            title="教师评语"
            type="success"
            :closable="false"
            show-icon
          >
            {{ currentReport.teacherComment }}
          </el-alert>
        </div>
      </div>

      <template #footer>
        <el-button @click="viewDialogVisible = false">关闭</el-button>
        <el-button @click="toggleFullscreen">
          {{ isFullscreen ? '退出全屏' : '全屏查看' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh, View, Edit, Delete } from '@element-plus/icons-vue'

export default {
  name: 'Reports',
  components: {
    Refresh, View, Edit, Delete
  },
  setup() {
    const router = useRouter()

    const reports = ref([])
    const viewDialogVisible = ref(false)
    const currentReport = ref(null)
    const isFullscreen = ref(false)

    const loadReports = () => {
      const savedReports = localStorage.getItem('experimentReports')
      if (savedReports) {
        reports.value = JSON.parse(savedReports)
      } else {
        reports.value = [
          {
            id: 'RPT001',
            experimentName: '搭建串联电路',
            purpose: '验证串联电路的电流和电压关系',
            data: '总电流: 0.0375 A\n总电压: 1.5 V\n总电阻: 40 Ω',
            conclusion: '串联电路中电流处处相等，总电压等于各部分电压之和。',
            submitTime: Date.now() - 86400000,
            status: 'submitted',
            score: 95,
            teacherComment: '实验数据准确，结论正确。',
            circuitData: {
              elements: [
                { type: 'battery', voltage: 1.5 },
                { type: 'resistor', resistance: 10 },
                { type: 'resistor', resistance: 10 },
                { type: 'bulb', resistance: 20 }
              ],
              results: {
                validCircuit: true,
                totalCurrent: 0.0375,
                totalVoltage: 1.5,
                totalResistance: 40
              }
            }
          },
          {
            id: 'RPT002',
            experimentName: '搭建并联电路',
            purpose: '探究并联电路的特点',
            data: '正在整理中...',
            conclusion: '',
            submitTime: Date.now() - 3600000,
            status: 'draft'
          }
        ]
      }
    }

    const saveReports = () => {
      localStorage.setItem('experimentReports', JSON.stringify(reports.value))
    }

    const formatTime = (timestamp) => {
      if (!timestamp) return '-'
      const date = new Date(timestamp)
      return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
      })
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

    const viewReport = (report) => {
      currentReport.value = report
      viewDialogVisible.value = true
    }

    const editReport = (report) => {
      ElMessage.info(`编辑报告: ${report.experimentName}`)
    }

    const deleteReport = (report) => {
      ElMessageBox.confirm(
        `确定要删除报告"${report.experimentName}"吗？此操作不可恢复。`,
        '确认删除',
        {
          confirmButtonText: '确定删除',
          cancelButtonText: '取消',
          type: 'warning'
        }
      ).then(() => {
        reports.value = reports.value.filter(r => r.id !== report.id)
        saveReports()
        ElMessage.success('报告已删除')
      }).catch(() => {})
    }

    const goToExperiment = () => {
      router.push('/experiments')
    }

    const toggleFullscreen = () => {
      isFullscreen.value = !isFullscreen.value
    }

    onMounted(() => {
      loadReports()
    })

    return {
      reports,
      viewDialogVisible,
      currentReport,
      isFullscreen,
      formatTime,
      getStatusType,
      getStatusText,
      viewReport,
      editReport,
      deleteReport,
      goToExperiment,
      loadReports,
      toggleFullscreen
    }
  }
}
</script>

<style scoped>
.reports-page {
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

.text-gray {
  color: #909399;
}

.report-detail {
  padding: 10px;
}

.report-content {
  padding: 15px;
  background: #f5f7fa;
  border-radius: 6px;
  line-height: 1.8;
  color: #606266;
  white-space: pre-wrap;
}

.report-content pre {
  margin: 0;
  font-family: inherit;
  white-space: pre-wrap;
}

.circuit-data {
  padding: 15px;
  background: #f5f7fa;
  border-radius: 6px;
}

.element-count {
  margin-top: 15px;
  color: #606266;
  font-size: 14px;
}

.teacher-comment {
  margin-top: 10px;
}

.score-text {
  font-size: 18px;
  font-weight: bold;
  color: #67c23a;
}
</style>
