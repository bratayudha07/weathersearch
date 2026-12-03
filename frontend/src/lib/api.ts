import type { WeatherReport } from '../types/weather'
import type {
  ComparisonResponse,
  WatchlistItem,
  WatchlistItemInput,
} from '../types/watchlist'

export class ApiError extends Error {
  status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function parseErrorMessage(
  response: Response,
  fallback: string,
): Promise<string> {
  try {
    const errorData = await response.json()
    if (typeof errorData?.detail === 'string') {
      return errorData.detail
    }
    if (typeof errorData?.message === 'string') {
      return errorData.message
    }
  } catch {
    // Gunakan pesan bawaan jika respons bukan JSON
  }
  return fallback
}

export async function fetchWeather(city: string): Promise<WeatherReport> {
  const query = encodeURIComponent(city.trim())
  const response = await fetch(`/api/weather?city=${query}`)

  if (!response.ok) {
    const message = await parseErrorMessage(
      response,
      'Gagal mengambil data cuaca dari server.',
    )
    throw new ApiError(response.status, message)
  }

  return (await response.json()) as WeatherReport
}

export async function fetchWatchlist(): Promise<WatchlistItem[]> {
  const response = await fetch('/api/watchlist')

  if (!response.ok) {
    const message = await parseErrorMessage(
      response,
      'Gagal memuat daftar kota pantau.',
    )
    throw new ApiError(response.status, message)
  }

  return (await response.json()) as WatchlistItem[]
}

export async function createWatchlistItem(
  input: WatchlistItemInput,
): Promise<WatchlistItem> {
  const response = await fetch('/api/watchlist', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  })

  if (!response.ok) {
    const message = await parseErrorMessage(
      response,
      'Gagal menambahkan kota ke daftar pantau.',
    )
    throw new ApiError(response.status, message)
  }

  return (await response.json()) as WatchlistItem
}

export async function updateWatchlistItem(
  itemId: number,
  input: WatchlistItemInput,
): Promise<WatchlistItem> {
  const response = await fetch(`/api/watchlist/${itemId}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  })

  if (!response.ok) {
    const message = await parseErrorMessage(
      response,
      'Gagal memperbarui kota pantau.',
    )
    throw new ApiError(response.status, message)
  }

  return (await response.json()) as WatchlistItem
}

export async function deleteWatchlistItem(itemId: number): Promise<void> {
  const response = await fetch(`/api/watchlist/${itemId}`, {
    method: 'DELETE',
  })

  if (!response.ok) {
    const message = await parseErrorMessage(
      response,
      'Gagal menghapus kota dari daftar pantau.',
    )
    throw new ApiError(response.status, message)
  }
}

export async function fetchComparison(): Promise<ComparisonResponse> {
  const response = await fetch('/api/comparison')

  if (!response.ok) {
    const message = await parseErrorMessage(
      response,
      'Gagal memuat perbandingan cuaca.',
    )
    throw new ApiError(response.status, message)
  }

  return (await response.json()) as ComparisonResponse
}