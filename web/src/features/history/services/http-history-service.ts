import type { DownloadFile } from '@/features/audit/types'
import { fetchDownload } from '@/lib/fetch-download'
import { responseError } from '@/lib/response-error'
import type { HistoryListing } from '../types'
import type { HistoryService } from './history-service'

const API_BASE = '/api/history'

async function requestOk(url: string, init?: RequestInit): Promise<Response> {
  const response = await fetch(url, init)
  if (!response.ok) throw await responseError(response, 'Permintaan riwayat gagal')
  return response
}

/** Layanan riwayat sungguhan: membaca folder `riwayat` yang disimpan mesin Python. */
export class HttpHistoryService implements HistoryService {
  readonly isSampleData = false

  async list(): Promise<HistoryListing> {
    const response = await requestOk(API_BASE, { cache: 'no-store' })
    return (await response.json()) as HistoryListing
  }

  async remove(id: string): Promise<void> {
    await requestOk(`${API_BASE}/${encodeURIComponent(id)}`, { method: 'DELETE' })
  }

  downloadEntry(id: string): Promise<DownloadFile> {
    return fetchDownload(`${API_BASE}/${encodeURIComponent(id)}/archive`, 'audit.zip')
  }

  downloadAll(): Promise<DownloadFile> {
    return fetchDownload(`${API_BASE}/archive`, 'riwayat-ethernal.zip')
  }
}
