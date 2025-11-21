/**
 * LLM Service API
 */
import { apiClient } from './client'
import type { Event } from '@/types/event'

const LLM_BASE_URL = import.meta.env.VITE_LLM_API_URL || 'http://localhost:8001'

// Create a separate client for LLM service
import axios, { AxiosInstance } from 'axios'

class LLMClient {
  private client: AxiosInstance

  constructor(baseURL: string = LLM_BASE_URL) {
    this.client = axios.create({
      baseURL,
      timeout: 30000, // 30 seconds for LLM responses
      headers: {
        'Content-Type': 'application/json'
      }
    })

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        console.error('LLM API Error:', error.response?.data || error.message)
        return Promise.reject(error)
      }
    )
  }

  async get<T>(url: string, config?: any): Promise<T> {
    const response = await this.client.get<T>(url, config)
    return response.data
  }

  async post<T>(url: string, data?: any, config?: any): Promise<T> {
    const response = await this.client.post<T>(url, data, config)
    return response.data
  }
}

const llmClient = new LLMClient()

// Types
export interface AIExplanation {
  explanation: string
  suggestion: string
  severity: string
}

export interface EventSummary {
  summary: string
  insights: string[]
  statistics: Record<string, any>
}

export interface QAResponse {
  answer: string
  data?: Record<string, any>
  confidence: number
}

/**
 * Explain a single event using AI
 */
export const explainEvent = async (event: Event): Promise<AIExplanation> => {
  try {
    // Transform Event to the format expected by LLM service
    const requestData = {
      event: {
        event_id: event.event_id,
        event_type: event.event_type,
        source_device_id: event.source_device_id,
        timestamp: event.timestamp,
        location: event.location,
        confidence: event.confidence,
        status: event.status,
        raw_data: event.raw_data,
        media: event.media,
        extra: event.extra
      },
      language: 'zh'
    }

    return await llmClient.post<AIExplanation>('/llm/explain-event', requestData)
  } catch (error) {
    console.error('Failed to explain event:', error)
    throw error
  }
}

/**
 * Generate summary for multiple events
 */
export const generateSummary = async (
  events: Event[],
  timeRange: { from: string; to: string }
): Promise<EventSummary> => {
  try {
    const requestData = {
      events: events.map((event) => ({
        event_id: event.event_id,
        event_type: event.event_type,
        source_device_id: event.source_device_id,
        timestamp: event.timestamp,
        location: event.location,
        confidence: event.confidence,
        status: event.status,
        raw_data: event.raw_data,
        media: event.media,
        extra: event.extra
      })),
      time_range: timeRange,
      language: 'zh'
    }

    return await llmClient.post<EventSummary>('/llm/summary', requestData)
  } catch (error) {
    console.error('Failed to generate summary:', error)
    throw error
  }
}

/**
 * Ask a question to the AI assistant
 */
export const askQuestion = async (query: string): Promise<QAResponse> => {
  try {
    const requestData = {
      query,
      context: {}
    }

    return await llmClient.post<QAResponse>('/llm/qa', requestData)
  } catch (error) {
    console.error('Failed to ask question:', error)
    throw error
  }
}

/**
 * Check if LLM service is available
 */
export const checkLLMHealth = async (): Promise<boolean> => {
  try {
    await llmClient.get('/health')
    return true
  } catch (error) {
    console.warn('LLM service not available:', error)
    return false
  }
}
