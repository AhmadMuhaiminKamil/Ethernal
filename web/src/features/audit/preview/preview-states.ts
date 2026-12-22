import { SAMPLE_ACTIVITIES } from '../fixtures/sample-activities'
import { SAMPLE_COMPILE_ERROR } from '../fixtures/sample-compile-error'
import { SAMPLE_PROJECT } from '../fixtures/sample-project'
import { EMPTY_REPORT, SAMPLE_REPORT } from '../fixtures/sample-report'
import { createSnapshot } from '../snapshot'
import type { AuditState } from '../state/audit-state'

/** Nama keadaan yang dapat dibuka langsung lewat `?state=` (untuk tangkapan layar laporan). */
export const PREVIEW_STATE_NAMES = [
  'kosong',
  'siap',
  'berjalan',
  'selesai',
  'selesai-nol',
  'gagal-kompilasi',
  'gagal-unggah',
] as const

export type PreviewStateName = (typeof PREVIEW_STATE_NAMES)[number]

const COMPLETED_STATUSES = ['done', 'done', 'done', 'done', 'done'] as const

function completedState(report: typeof SAMPLE_REPORT): AuditState {
  return {
    phase: 'completed',
    project: SAMPLE_PROJECT,
    report,
    snapshot: createSnapshot({ statuses: COMPLETED_STATUSES, outcome: 'completed', report }),
  }
}

export const PREVIEW_STATES: Record<PreviewStateName, AuditState> = {
  kosong: { phase: 'empty' },
  siap: { phase: 'ready', project: SAMPLE_PROJECT, error: null },
  berjalan: {
    phase: 'running',
    project: SAMPLE_PROJECT,
    snapshot: createSnapshot({
      statuses: ['done', 'running', 'waiting', 'waiting', 'waiting'],
      runningFraction: 0.3,
      categoryProgress: { current: 4, total: 10 },
      activities: SAMPLE_ACTIVITIES,
      liveThought: 'deposit uses getPrice to decide how many tokens to mint',
    }),
  },
  selesai: completedState(SAMPLE_REPORT),
  'selesai-nol': completedState(EMPTY_REPORT),
  'gagal-kompilasi': {
    phase: 'compile-failed',
    project: SAMPLE_PROJECT,
    snapshot: createSnapshot({
      statuses: ['failed', 'waiting', 'waiting', 'waiting', 'waiting'],
      outcome: 'compile-failed',
      compileError: SAMPLE_COMPILE_ERROR,
    }),
  },
  'gagal-unggah': {
    phase: 'upload-error',
    message: 'Folder tidak berisi berkas Solidity (.sol). Pilih folder proyek yang benar.',
  },
}
