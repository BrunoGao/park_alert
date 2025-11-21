/**
 * Event Store
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type {
  Event,
  EventListResponse,
  EventType,
  EventStatus,
  StatsSummary,
  HeatmapResponse
} from '@/types/event'
import { getEvents, getEvent, updateEvent, getStatsSummary, getHeatmap } from '@/api/events'

export const useEventStore = defineStore('event', () => {
  // State
  const events = ref<Event[]>([])
  const currentEvent = ref<Event | null>(null)
  const total = ref(0)
  const page = ref(1)
  const pageSize = ref(20)
  const loading = ref(false)
  const stats = ref<StatsSummary | null>(null)
  const heatmapData = ref<HeatmapResponse | null>(null)

  // Computed
  const totalPages = computed(() => Math.ceil(total.value / pageSize.value))

  // Actions
  const fetchEvents = async (query: {
    page?: number
    page_size?: number
    event_type?: EventType
    status?: EventStatus
    time_from?: string
    time_to?: string
    area_name?: string
  } = {}) => {
    loading.value = true
    try {
      const response = await getEvents({
        page: query.page || page.value,
        page_size: query.page_size || pageSize.value,
        ...query
      })
      events.value = response.events
      total.value = response.total
      page.value = response.page
      pageSize.value = response.page_size
    } catch (error) {
      console.error('Failed to fetch events:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const fetchEvent = async (eventId: string) => {
    loading.value = true
    try {
      currentEvent.value = await getEvent(eventId)
    } catch (error) {
      console.error('Failed to fetch event:', error)
      throw error
    } finally {
      loading.value = false
    }
  }

  const updateEventStatus = async (
    eventId: string,
    data: {
      status?: EventStatus
      handled_by?: string
      handling_notes?: string
    }
  ) => {
    try {
      const updatedEvent = await updateEvent(eventId, data)
      // Update in list
      const index = events.value.findIndex((e) => e.event_id === eventId)
      if (index !== -1) {
        events.value[index] = updatedEvent
      }
      // Update current event
      if (currentEvent.value?.event_id === eventId) {
        currentEvent.value = updatedEvent
      }
      return updatedEvent
    } catch (error) {
      console.error('Failed to update event:', error)
      throw error
    }
  }

  const fetchStats = async (days: number = 7) => {
    try {
      stats.value = await getStatsSummary(days)
    } catch (error) {
      console.error('Failed to fetch stats:', error)
      throw error
    }
  }

  const fetchHeatmap = async (query: { days?: number; event_type?: EventType } = {}) => {
    try {
      heatmapData.value = await getHeatmap(query)
    } catch (error) {
      console.error('Failed to fetch heatmap:', error)
      throw error
    }
  }

  return {
    // State
    events,
    currentEvent,
    total,
    page,
    pageSize,
    loading,
    stats,
    heatmapData,
    // Computed
    totalPages,
    // Actions
    fetchEvents,
    fetchEvent,
    updateEventStatus,
    fetchStats,
    fetchHeatmap
  }
})
