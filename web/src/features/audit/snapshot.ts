import { AUDIT_STAGES } from './constants/stages'
import type {
  AuditOutcome,
  AuditReport,
  AuditSnapshot,
  CategoryProgress,
  StageState,
  StageStatus,
} from './types'

/** Membuat daftar tahap dari status per tahap (urutan sama dengan `AUDIT_STAGES`). */
export function createStageStates(statuses: readonly StageStatus[]): StageState[] {
  return AUDIT_STAGES.map((stage, index) => ({
    id: stage.id,
    status: statuses[index] ?? 'waiting',
  }))
}

/**
 * Menghitung kemajuan keseluruhan (0 sampai 100) dari bobot tahap.
 * `runningFraction` adalah porsi tahap yang sedang berjalan yang sudah selesai (0 sampai 1).
 */
export function computeProgress(stages: readonly StageState[], runningFraction: number): number {
  const total = AUDIT_STAGES.reduce((sum, stage) => {
    const status = stages.find((candidate) => candidate.id === stage.id)?.status
    if (status === 'done') return sum + stage.weight
    if (status === 'running') return sum + stage.weight * runningFraction
    return sum
  }, 0)
  return Math.round(total)
}

interface SnapshotOptions {
  statuses: readonly StageStatus[]
  runningFraction?: number
  categoryProgress?: CategoryProgress | null
  outcome?: AuditOutcome
  compileError?: string | null
  report?: AuditReport | null
}

export function createSnapshot({
  statuses,
  runningFraction = 0,
  categoryProgress = null,
  outcome = 'running',
  compileError = null,
  report = null,
}: SnapshotOptions): AuditSnapshot {
  const stages = createStageStates(statuses)
  return {
    stages,
    progressPercent: computeProgress(stages, runningFraction),
    categoryProgress,
    outcome,
    compileError,
    report,
  }
}

/** Keadaan sesaat setelah audit dimulai: tahap pertama berjalan, kemajuan 0%. */
export const INITIAL_RUNNING_SNAPSHOT: AuditSnapshot = createSnapshot({
  statuses: ['running', 'waiting', 'waiting', 'waiting', 'waiting'],
})
