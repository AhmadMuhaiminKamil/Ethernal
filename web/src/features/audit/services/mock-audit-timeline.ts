import { CATEGORY_COUNT } from '../constants/categories'
import { STAGE_COUNT } from '../constants/stages'
import { SAMPLE_ACTIVITIES } from '../fixtures/sample-activities'
import { SAMPLE_COMPILE_ERROR } from '../fixtures/sample-compile-error'
import { EMPTY_REPORT, SAMPLE_REPORT } from '../fixtures/sample-report'
import { createSnapshot } from '../snapshot'
import type { AuditSnapshot, StageStatus } from '../types'

export type MockOutcome = 'completed' | 'completed-empty' | 'compile-failed'

export interface TimelineStep {
  /** Jeda sebelum potret ini dikirim, dihitung dari potret sebelumnya (milidetik). */
  delayMs: number
  snapshot: AuditSnapshot
}

const PREPROCESS_MS = 1500
const CATEGORY_MS = 1200
const STAGE_STEP_MS = 1500

/** Status kelima tahap saat `runningStage` berjalan: sebelumnya selesai, sesudahnya menunggu. */
function statusesFor(runningStage: number): StageStatus[] {
  return Array.from({ length: STAGE_COUNT }, (_, index): StageStatus => {
    const stage = index + 1
    if (stage < runningStage) return 'done'
    return stage === runningStage ? 'running' : 'waiting'
  })
}

function buildCompileFailure(): TimelineStep {
  return {
    delayMs: PREPROCESS_MS,
    snapshot: createSnapshot({
      statuses: ['failed', 'waiting', 'waiting', 'waiting', 'waiting'],
      outcome: 'compile-failed',
      compileError: SAMPLE_COMPILE_ERROR,
    }),
  }
}

/** Tahap 2: agen memeriksa satu kategori demi satu kategori. */
function buildCategorySteps(): TimelineStep[] {
  return Array.from({ length: CATEGORY_COUNT }, (_, index) => {
    const current = index + 1
    return {
      delayMs: current === 1 ? PREPROCESS_MS : CATEGORY_MS,
      snapshot: createSnapshot({
        statuses: statusesFor(2),
        runningFraction: index / CATEGORY_COUNT,
        categoryProgress: { current, total: CATEGORY_COUNT },
        activities: SAMPLE_ACTIVITIES.slice(0, current + 2),
      }),
    }
  })
}

/** Tahap 3 sampai 5: masing-masing dikirim saat mulai dan saat separuh jalan. */
function buildLaterStageSteps(): TimelineStep[] {
  return [3, 4, 5].flatMap((stage, index) => [
    {
      delayMs: index === 0 ? CATEGORY_MS : STAGE_STEP_MS,
      snapshot: createSnapshot({
        statuses: statusesFor(stage),
        activities: SAMPLE_ACTIVITIES,
      }),
    },
    {
      delayMs: STAGE_STEP_MS,
      snapshot: createSnapshot({
        statuses: statusesFor(stage),
        runningFraction: 0.5,
        activities: SAMPLE_ACTIVITIES,
      }),
    },
  ])
}

function buildCompletion(outcome: MockOutcome): TimelineStep {
  return {
    delayMs: STAGE_STEP_MS,
    snapshot: createSnapshot({
      statuses: Array.from({ length: STAGE_COUNT }, (): StageStatus => 'done'),
      outcome: 'completed',
      activities: SAMPLE_ACTIVITIES,
      report: outcome === 'completed' ? SAMPLE_REPORT : EMPTY_REPORT,
    }),
  }
}

/**
 * Menyusun urutan potret yang meniru jalannya audit untuk layanan mock.
 * Fungsi murni: tidak memakai timer, sehingga mudah diuji.
 */
export function buildMockTimeline(outcome: MockOutcome): TimelineStep[] {
  const start: TimelineStep = {
    delayMs: 0,
    snapshot: createSnapshot({ statuses: statusesFor(1) }),
  }
  if (outcome === 'compile-failed') return [start, buildCompileFailure()]

  return [start, ...buildCategorySteps(), ...buildLaterStageSteps(), buildCompletion(outcome)]
}
