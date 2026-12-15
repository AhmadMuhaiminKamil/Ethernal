import { firstParam, type SearchParams } from '@/lib/search-params'
import type { MockOutcome } from '../services/mock-audit-timeline'
import type { AuditState } from '../state/audit-state'
import { PREVIEW_STATE_NAMES, PREVIEW_STATES, type PreviewStateName } from './preview-states'

export type { SearchParams }

export interface PreviewOptions {
  /** Keadaan awal dari `?state=`; `null` berarti halaman berjalan normal. */
  initialState: AuditState | null
  /** `?freeze=1`: matikan animasi agar tangkapan layar stabil. */
  freeze: boolean
  /** `?expand=1`: buka semua bagian yang relevan, tanpa diciutkan. */
  expandAll: boolean
  /** `?demo=0`: sembunyikan penanda "Data contoh". */
  showSampleBadge: boolean
  /** `?mock=`: hasil yang dimainkan layanan mock saat audit dijalankan. */
  mockOutcome: MockOutcome
}

const MOCK_OUTCOMES: Record<string, MockOutcome> = {
  selesai: 'completed',
  'selesai-nol': 'completed-empty',
  'gagal-kompilasi': 'compile-failed',
}

function isPreviewStateName(value: string | undefined): value is PreviewStateName {
  return PREVIEW_STATE_NAMES.some((name) => name === value)
}

export function parsePreviewParams(params: SearchParams): PreviewOptions {
  const stateName = firstParam(params.state)
  const mock = firstParam(params.mock)

  return {
    initialState: isPreviewStateName(stateName) ? PREVIEW_STATES[stateName] : null,
    freeze: firstParam(params.freeze) === '1',
    expandAll: firstParam(params.expand) === '1',
    showSampleBadge: firstParam(params.demo) !== '0',
    mockOutcome: (mock && MOCK_OUTCOMES[mock]) || 'completed',
  }
}
