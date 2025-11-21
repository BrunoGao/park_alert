<template>
  <div class="dashboard">
    <div class="dashboard-header">
      <h1>香蜜湖公园 AI 安全监控大屏</h1>
      <div class="current-time">{{ currentTime }}</div>
    </div>

    <div class="dashboard-content">
      <!-- Left panel: Statistics -->
      <div class="left-panel">
        <el-card class="stats-card">
          <template #header>
            <div class="card-header">
              <span>今日告警统计</span>
              <el-button :icon="Refresh" circle size="small" @click="refreshData" />
            </div>
          </template>
          <div v-if="stats" class="stats-content">
            <div class="stat-item total">
              <div class="stat-label">总告警数</div>
              <div class="stat-value">{{ stats.total_events }}</div>
            </div>

            <!-- Chart visualization -->
            <div class="chart-wrapper" v-if="stats.events_by_type.length > 0">
              <StatsChart :data="stats.events_by_type" type="bar" />
            </div>
          </div>
          <el-empty v-else description="暂无数据" />
        </el-card>

        <el-card class="status-card">
          <template #header>状态分布</template>
          <div v-if="stats" class="status-content">
            <div v-for="(count, status) in stats.events_by_status" :key="status" class="status-item">
              <el-tag :type="statusTagType(status as EventStatus)">
                {{ eventStatusNames[status as EventStatus] }}
              </el-tag>
              <span class="status-count">{{ count }}</span>
            </div>
          </div>
        </el-card>
      </div>

      <!-- Center panel: Map and Charts -->
      <div class="center-panel">
        <el-card class="map-card">
          <template #header>
            <div class="card-header">
              <span>事件类型分布</span>
            </div>
          </template>
          <div v-if="stats && stats.events_by_type.length > 0" class="chart-wrapper large">
            <StatsChart :data="stats.events_by_type" type="pie" />
          </div>
          <el-empty v-else description="暂无数据" />
        </el-card>
      </div>

      <!-- Right panel: Event list -->
      <div class="right-panel">
        <el-card class="events-card">
          <template #header>
            <div class="card-header">
              <span>实时告警列表</span>
              <el-badge :value="events.length" type="danger" />
            </div>
          </template>

          <!-- Filters -->
          <div class="filters">
            <el-select
              v-model="selectedEventType"
              placeholder="事件类型"
              clearable
              size="small"
              @change="handleFilterChange"
            >
              <el-option
                v-for="type in Object.keys(eventTypeNames)"
                :key="type"
                :label="eventTypeNames[type as EventType]"
                :value="type"
              />
            </el-select>

            <el-select
              v-model="selectedStatus"
              placeholder="状态"
              clearable
              size="small"
              @change="handleFilterChange"
            >
              <el-option
                v-for="status in Object.keys(eventStatusNames)"
                :key="status"
                :label="eventStatusNames[status as EventStatus]"
                :value="status"
              />
            </el-select>
          </div>

          <div class="events-list">
            <div
              v-for="event in events"
              :key="event.event_id"
              class="event-item"
              @click="handleEventClick(event)"
            >
              <div class="event-header">
                <el-tag :type="eventTypeTagType(event.event_type)">
                  {{ eventTypeNames[event.event_type] }}
                </el-tag>
                <span class="event-time">{{ formatTime(event.timestamp) }}</span>
              </div>
              <div class="event-body">
                <div class="event-location">
                  <el-icon><Location /></el-icon>
                  {{ event.location.area_name || '未知位置' }}
                </div>
                <div class="event-confidence">置信度: {{ (event.confidence * 100).toFixed(1) }}%</div>
              </div>
            </div>
            <el-empty v-if="events.length === 0" description="暂无告警" />
          </div>
        </el-card>
      </div>
    </div>

    <!-- Event Detail Dialog -->
    <EventDetailDialog
      v-model="showDetailDialog"
      :event="selectedEvent"
      @updated="handleEventUpdated"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { Refresh, Location } from '@element-plus/icons-vue'
import { useEventStore } from '@/stores/event'
import { storeToRefs } from 'pinia'
import type { Event, EventType, EventStatus } from '@/types/event'
import dayjs from 'dayjs'
import EventDetailDialog from '@/components/EventDetailDialog.vue'
import StatsChart from '@/components/StatsChart.vue'

const eventStore = useEventStore()
const { events, stats } = storeToRefs(eventStore)

const currentTime = ref('')
const showDetailDialog = ref(false)
const selectedEvent = ref<Event | null>(null)
const selectedEventType = ref<EventType | null>(null)
const selectedStatus = ref<EventStatus | null>(null)
let timer: number | null = null

// Event type names
const eventTypeNames: Record<EventType, string> = {
  SMOKING: '抽烟',
  FALL: '跌倒',
  SMOKE: '烟雾',
  FIRE: '火焰',
  TRASH: '垃圾',
  FIGHT: '打架'
}

// Event status names
const eventStatusNames: Record<EventStatus, string> = {
  NEW: '新告警',
  CONFIRMED: '已确认',
  DISMISSED: '已忽略',
  HANDLED: '已处理'
}

// Update current time
const updateTime = () => {
  currentTime.value = dayjs().format('YYYY-MM-DD HH:mm:ss')
}

// Format timestamp
const formatTime = (timestamp: string) => {
  return dayjs(timestamp).format('MM-DD HH:mm:ss')
}

// Get tag type for event type
const eventTypeTagType = (type: EventType) => {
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

// Get tag type for status
const statusTagType = (status: EventStatus) => {
  const statusMap = {
    NEW: 'danger',
    CONFIRMED: 'warning',
    DISMISSED: 'info',
    HANDLED: 'success'
  }
  return statusMap[status] || 'info'
}

// Handle event click
const handleEventClick = (event: Event) => {
  selectedEvent.value = event
  showDetailDialog.value = true
}

// Handle filter change
const handleFilterChange = async () => {
  await eventStore.fetchEvents({
    event_type: selectedEventType.value || undefined,
    status: selectedStatus.value || undefined,
    page_size: 50
  })
}

// Handle event updated
const handleEventUpdated = async () => {
  await refreshData()
}

// Refresh data
const refreshData = async () => {
  await Promise.all([
    handleFilterChange(),
    eventStore.fetchStats(1)
  ])
}

onMounted(async () => {
  updateTime()
  timer = window.setInterval(updateTime, 1000)

  // Initial data load
  await refreshData()

  // Auto refresh every 30 seconds
  window.setInterval(refreshData, 30000)
})

onUnmounted(() => {
  if (timer) {
    clearInterval(timer)
  }
})
</script>

<style scoped>
.dashboard {
  width: 100vw;
  height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
  box-sizing: border-box;
  overflow: hidden;
}

.dashboard-header {
  text-align: center;
  color: white;
  margin-bottom: 20px;
}

.dashboard-header h1 {
  font-size: 32px;
  margin: 0 0 10px 0;
}

.current-time {
  font-size: 18px;
  opacity: 0.9;
}

.dashboard-content {
  display: grid;
  grid-template-columns: 300px 1fr 400px;
  gap: 20px;
  height: calc(100vh - 120px);
}

.left-panel,
.center-panel,
.right-panel {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stats-card {
  flex: 0 0 auto;
}

.stats-content {
  padding: 10px 0;
}

.stat-item.total {
  text-align: center;
  padding: 20px 0;
  border-bottom: 1px solid #eee;
  margin-bottom: 15px;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 36px;
  font-weight: bold;
  color: #409eff;
}

.stat-types {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.stat-type-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #f5f7fa;
  border-radius: 4px;
}

.type-name {
  font-size: 14px;
  color: #606266;
}

.type-count {
  font-size: 18px;
  font-weight: bold;
  color: #409eff;
}

.status-card {
  flex: 1 1 auto;
}

.status-content {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.status-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.status-count {
  font-weight: bold;
  font-size: 16px;
}

.map-card {
  height: 100%;
}

.map-placeholder {
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  color: #909399;
}

.map-placeholder .hint {
  font-size: 14px;
  margin-top: 10px;
}

.events-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.events-list {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.event-item {
  padding: 12px;
  background: #f5f7fa;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.event-item:hover {
  background: #e4e7ed;
  transform: translateX(-5px);
}

.event-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.event-time {
  font-size: 12px;
  color: #909399;
}

.event-body {
  font-size: 13px;
  color: #606266;
}

.event-location {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-bottom: 4px;
}

.event-confidence {
  color: #909399;
  font-size: 12px;
}

.filters {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
  padding: 0 4px;
}

.filters .el-select {
  flex: 1;
}

.chart-wrapper {
  height: 200px;
  margin-top: 16px;
}

.chart-wrapper.large {
  height: 100%;
  min-height: 400px;
}
</style>
