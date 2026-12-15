import { firstParam, type SearchParams } from '@/lib/search-params'
import type { HistorySource } from '../services/create-history-service'

export interface HistoryPreviewOptions {
  /** `?state=contoh` memakai empat audit contoh tetap, `?state=kosong` riwayat kosong. */
  source: HistorySource
  /** `?freeze=1`: matikan animasi agar tangkapan layar stabil. */
  freeze: boolean
  /** `?demo=0`: sembunyikan penanda "Data contoh". */
  showSampleBadge: boolean
}

const SOURCE_BY_STATE: Record<string, HistorySource> = {
  contoh: 'sample',
  kosong: 'empty',
}

export function parseHistoryPreview(params: SearchParams): HistoryPreviewOptions {
  const state = firstParam(params.state)
  return {
    source: (state && SOURCE_BY_STATE[state]) || 'storage',
    freeze: firstParam(params.freeze) === '1',
    showSampleBadge: firstParam(params.demo) !== '0',
  }
}
