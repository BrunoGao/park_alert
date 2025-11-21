/**
 * Event type definitions
 */

export enum EventType {
  SMOKING = 'SMOKING',
  FALL = 'FALL',
  SMOKE = 'SMOKE',
  FIRE = 'FIRE',
  TRASH = 'TRASH',
  FIGHT = 'FIGHT'
}

export enum EventStatus {
  NEW = 'NEW',
  CONFIRMED = 'CONFIRMED',
  DISMISSED = 'DISMISSED',
  HANDLED = 'HANDLED'
}

export interface Location {
  lat?: number
  lng?: number
  area_name?: string
  map_x?: number
  map_y?: number
}

export interface Media {
  snapshot_url?: string
  clip_url?: string
}

export interface Event {
  event_id: string
  event_type: EventType
  source_device_id: string
  timestamp: string
  location: Location
  confidence: number
  status: EventStatus
  raw_data?: Record<string, any>
  media: Media
  extra?: Record<string, any>
  created_at: string
  updated_at?: string
}

export interface EventListResponse {
  total: number
  page: number
  page_size: number
  events: Event[]
}

export interface EventCountByType {
  event_type: EventType
  count: number
}

export interface StatsSummary {
  total_events: number
  events_by_type: EventCountByType[]
  events_by_status: Record<string, number>
  time_range: {
    from: string
    to: string
  }
}

export interface HeatmapPoint {
  lat: number
  lng: number
  count: number
  area_name?: string
}

export interface HeatmapResponse {
  points: HeatmapPoint[]
}
