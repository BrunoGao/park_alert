<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'
import type { EventCountByType, EventType } from '@/types/event'

const props = defineProps<{
  data: EventCountByType[]
  type?: 'pie' | 'bar'
}>()

const chartRef = ref<HTMLElement>()
let chartInstance: echarts.ECharts | null = null

// Event type names in Chinese
const eventTypeNames: Record<EventType, string> = {
  SMOKING: '抽烟',
  FALL: '跌倒',
  SMOKE: '烟雾',
  FIRE: '火焰',
  TRASH: '垃圾',
  FIGHT: '打架'
}

// Event type colors
const eventTypeColors: Record<EventType, string> = {
  SMOKING: '#E6A23C',
  FALL: '#F56C6C',
  SMOKE: '#909399',
  FIRE: '#F56C6C',
  TRASH: '#67C23A',
  FIGHT: '#F56C6C'
}

const initChart = () => {
  if (!chartRef.value) return

  chartInstance = echarts.init(chartRef.value)

  updateChart()
}

const updateChart = () => {
  if (!chartInstance) return

  const chartType = props.type || 'pie'

  if (chartType === 'pie') {
    const option: echarts.EChartsOption = {
      tooltip: {
        trigger: 'item',
        formatter: '{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'vertical',
        right: 10,
        top: 'center',
        textStyle: {
          color: '#606266'
        }
      },
      series: [
        {
          name: '事件类型',
          type: 'pie',
          radius: ['40%', '70%'],
          avoidLabelOverlap: true,
          itemStyle: {
            borderRadius: 10,
            borderColor: '#fff',
            borderWidth: 2
          },
          label: {
            show: true,
            formatter: '{b}\n{c}'
          },
          emphasis: {
            label: {
              show: true,
              fontSize: 16,
              fontWeight: 'bold'
            }
          },
          data: props.data.map((item) => ({
            name: eventTypeNames[item.event_type] || item.event_type,
            value: item.count,
            itemStyle: {
              color: eventTypeColors[item.event_type] || '#909399'
            }
          }))
        }
      ]
    }

    chartInstance.setOption(option)
  } else if (chartType === 'bar') {
    const option: echarts.EChartsOption = {
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'shadow'
        }
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: props.data.map((item) => eventTypeNames[item.event_type] || item.event_type),
        axisLabel: {
          color: '#606266'
        }
      },
      yAxis: {
        type: 'value',
        axisLabel: {
          color: '#606266'
        }
      },
      series: [
        {
          name: '数量',
          type: 'bar',
          barWidth: '60%',
          data: props.data.map((item) => ({
            value: item.count,
            itemStyle: {
              color: eventTypeColors[item.event_type] || '#909399'
            }
          })),
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }
      ]
    }

    chartInstance.setOption(option)
  }
}

const resizeChart = () => {
  chartInstance?.resize()
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', resizeChart)
})

onUnmounted(() => {
  window.removeEventListener('resize', resizeChart)
  chartInstance?.dispose()
})

watch(() => props.data, updateChart, { deep: true })
watch(() => props.type, updateChart)
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 100%;
  min-height: 200px;
}
</style>
