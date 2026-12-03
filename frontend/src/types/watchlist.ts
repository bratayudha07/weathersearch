import type { WeatherReport } from './weather'

export type WatchlistItem = {
  id: number
  city: string
  label: string | null
  position: number
  created_at: string
}

export type WatchlistItemInput = {
  city?: string
  label?: string | null
  position?: number
}

export type ComparisonRow = {
  city: string
  label: string | null
  report: WeatherReport | null
  error: string | null
}

export type ComparisonResponse = {
  items: ComparisonRow[]
}