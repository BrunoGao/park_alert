<template>
  <el-dialog
    v-model="visible"
    :title="dialogTitle"
    width="800px"
    @close="handleClose"
  >
    <div v-if="event" class="event-detail">
      <!-- Event Header -->
      <div class="detail-section">
        <h3>基本信息</h3>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="事件ID">{{ event.event_id }}</el-descriptions-item>
          <el-descriptions-item label="事件类型">
            <el-tag :type="getEventTypeTag(event.event_type)">
              {{ getEventTypeName(event.event_type) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="发生时间">
            {{ formatDateTime(event.timestamp) }}
          </el-descriptions-item>
          <el-descriptions-item label="设备ID">{{ event.source_device_id }}</el-descriptions-item>
          <el-descriptions-item label="位置">
            {{ event.location.area_name || '未知位置' }}
          </el-descriptions-item>
          <el-descriptions-item label="置信度">
            <el-progress
              :percentage="(event.confidence * 100)"
              :color="getConfidenceColor(event.confidence)"
            />
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusTagType(event.status)">
              {{ getStatusName(event.status) }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </div>

      <!-- Snapshot Image -->
      <div v-if="event.media.snapshot_url" class="detail-section">
        <h3>现场截图</h3>
        <div class="snapshot-container">
          <el-image
            :src="event.media.snapshot_url"
            fit="contain"
            :preview-src-list="[event.media.snapshot_url]"
          >
            <template #error>
              <div class="image-error">
                <el-icon :size="50"><Picture /></el-icon>
                <p>图片加载失败</p>
              </div>
            </template>
          </el-image>
        </div>
      </div>

      <!-- AI Explanation (if available) -->
      <div v-if="aiExplanation" class="detail-section">
        <h3>AI 分析</h3>
        <el-alert :title="aiExplanation.explanation" type="info" :closable="false">
          <p><strong>处理建议：</strong>{{ aiExplanation.suggestion }}</p>
          <p><strong>严重程度：</strong>{{ getSeverityName(aiExplanation.severity) }}</p>
        </el-alert>
      </div>

      <!-- Raw Data -->
      <div v-if="event.raw_data" class="detail-section">
        <h3>检测详情</h3>
        <el-collapse>
          <el-collapse-item title="查看原始数据" name="raw">
            <pre class="raw-data">{{ JSON.stringify(event.raw_data, null, 2) }}</pre>
          </el-collapse-item>
        </el-collapse>
      </div>

      <!-- Actions -->
      <div class="detail-section">
        <h3>处理操作</h3>
        <el-space wrap>
          <el-button
            v-if="event.status === 'NEW'"
            type="primary"
            @click="handleStatusChange('CONFIRMED')"
          >
            确认告警
          </el-button>
          <el-button
            v-if="event.status === 'NEW' || event.status === 'CONFIRMED'"
            type="success"
            @click="handleStatusChange('HANDLED')"
          >
            标记已处理
          </el-button>
          <el-button
            v-if="event.status === 'NEW'"
            type="info"
            @click="handleStatusChange('DISMISSED')"
          >
            忽略告警
          </el-button>
          <el-button @click="loadAIExplanation" :loading="loadingAI">
            <el-icon><MagicStick /></el-icon>
            AI 解释
          </el-button>
        </el-space>
      </div>
    </div>

    <template #footer>
      <el-button @click="visible = false">关闭</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { Picture, MagicStick } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import type { Event, EventType, EventStatus } from '@/types/event'
import { updateEvent } from '@/api/events'
import dayjs from 'dayjs'

interface AIExplanation {
  explanation: string
  suggestion: string
  severity: string
}

const props = defineProps<{
  modelValue: boolean
  event: Event | null
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
  (e: 'updated'): void
}>()

const visible = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value)
})

const aiExplanation = ref<AIExplanation | null>(null)
const loadingAI = ref(false)

const dialogTitle = computed(() => {
  if (!props.event) return '事件详情'
  return `${getEventTypeName(props.event.event_type)} - ${props.event.location.area_name || '未知位置'}`
})

// Event type names
const eventTypeNames: Record<EventType, string> = {
  SMOKING: '抽烟',
  FALL: '跌倒',
  SMOKE: '烟雾',
  FIRE: '火焰',
  TRASH: '垃圾',
  FIGHT: '打架'
}

const statusNames: Record<EventStatus, string> = {
  NEW: '新告警',
  CONFIRMED: '已确认',
  DISMISSED: '已忽略',
  HANDLED: '已处理'
}

const getEventTypeName = (type: EventType) => eventTypeNames[type] || type
const getStatusName = (status: EventStatus) => statusNames[status] || status

const getEventTypeTag = (type: EventType) => {
  const typeMap = {
    SMOKING: 'warning',
    FALL: 'danger',
    SMOKE: 'warning',
    FIRE: 'danger',
    TRASH: 'info',
    FIGHT: 'danger'
  }
  return typeMap[type] || 'info'
}

const getStatusTagType = (status: EventStatus) => {
  const statusMap = {
    NEW: 'danger',
    CONFIRMED: 'warning',
    DISMISSED: 'info',
    HANDLED: 'success'
  }
  return statusMap[status] || 'info'
}

const getConfidenceColor = (confidence: number) => {
  if (confidence >= 0.8) return '#67C23A'
  if (confidence >= 0.6) return '#E6A23C'
  return '#F56C6C'
}

const formatDateTime = (timestamp: string) => {
  return dayjs(timestamp).format('YYYY-MM-DD HH:mm:ss')
}

const getSeverityName = (severity: string) => {
  const map: Record<string, string> = {
    HIGH: '高',
    MEDIUM: '中',
    LOW: '低'
  }
  return map[severity] || severity
}

const handleClose = () => {
  aiExplanation.value = null
}

const handleStatusChange = async (newStatus: EventStatus) => {
  if (!props.event) return

  try {
    await updateEvent(props.event.event_id, {
      status: newStatus,
      handled_by: 'admin',
      handling_notes: `通过大屏更新为${getStatusName(newStatus)}`
    })

    ElMessage.success('状态更新成功')
    emit('updated')
    visible.value = false
  } catch (error) {
    ElMessage.error('状态更新失败')
    console.error(error)
  }
}

const loadAIExplanation = async () => {
  if (!props.event) return

  loadingAI.value = true

  try {
    // TODO: Call LLM service API
    // For now, simulate response
    await new Promise((resolve) => setTimeout(resolve, 1500))

    aiExplanation.value = {
      explanation: `检测到${getEventTypeName(props.event.event_type)}事件，位于${
        props.event.location.area_name
      }区域。`,
      suggestion: '建议立即派遣工作人员前往现场核实情况并进行处理。',
      severity: 'MEDIUM'
    }

    ElMessage.success('AI 分析完成')
  } catch (error) {
    ElMessage.error('AI 分析失败')
    console.error(error)
  } finally {
    loadingAI.value = false
  }
}
</script>

<style scoped>
.event-detail {
  max-height: 70vh;
  overflow-y: auto;
}

.detail-section {
  margin-bottom: 24px;
}

.detail-section h3 {
  margin-bottom: 12px;
  color: #303133;
  font-size: 16px;
  font-weight: 500;
}

.snapshot-container {
  width: 100%;
  max-height: 400px;
  display: flex;
  justify-content: center;
  background: #f5f7fa;
  border-radius: 4px;
  padding: 16px;
}

.snapshot-container :deep(.el-image) {
  max-width: 100%;
  max-height: 400px;
}

.image-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  color: #909399;
}

.raw-data {
  background: #f5f7fa;
  padding: 12px;
  border-radius: 4px;
  font-size: 12px;
  line-height: 1.6;
  overflow-x: auto;
}

.el-alert {
  margin-top: 8px;
}

.el-alert p {
  margin: 8px 0;
  line-height: 1.6;
}
</style>
