/**
 * Events API
 */
import { apiClient } from './client'
import type {
  Event,
  EventListResponse,
  EventType,
  EventStatus,
  StatsSummary,
  HeatmapResponse
} from '@/types/event'

export interface EventQuery {
  page?: number
  page_size?: number
  event_type?: EventType
  status?: EventStatus
  time_from?: string
  time_to?: string
  area_name?: string
}

export interface StatsQuery {
  days?: number
  event_type?: EventType
}

/**
 * Get event list
 */
export const getEvents = async (query: EventQuery = {}): Promise<EventListResponse> => {
  return apiClient.get<EventListResponse>('/api/events', {
    params: query
  })
}

/**
 * Get single event by ID
 */
export const getEvent = async (eventId: string): Promise<Event> => {
  return apiClient.get<Event>(`/api/events/${eventId}`)
}

/**
 * Update event status
 */
export const updateEvent = async (
  eventId: string,
  data: {
    status?: EventStatus
    handled_by?: string
    handling_notes?: string
  }
): Promise<Event> => {
  return apiClient.patch<Event>(`/api/events/${eventId}`, data)
}

/**
 * Get statistics summary
 */
export const getStatsSummary = async (days: number = 7): Promise<StatsSummary> => {
  return apiClient.get<StatsSummary>('/api/stats/summary', {
    params: { days }
  })
}

/**
 * Get heatmap data
 */
export const getHeatmap = async (query: StatsQuery = {}): Promise<HeatmapResponse> => {
  return apiClient.get<HeatmapResponse>('/api/stats/heatmap', {
    params: query
  })
}
