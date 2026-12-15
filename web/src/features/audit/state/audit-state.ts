import type { AuditReport, AuditSnapshot, ProjectSummary } from '../types'

/**
 * Keadaan halaman audit. Setiap fase memuat hanya data yang pasti ada pada fase itu,
 * sehingga komponen tidak perlu memeriksa nilai yang mungkin kosong.
 */
export type AuditState =
  | { phase: 'empty' }
  | { phase: 'upload-error'; message: string }
  | { phase: 'ready'; project: ProjectSummary; error: string | null }
  | { phase: 'running'; project: ProjectSummary; snapshot: AuditSnapshot }
  | { phase: 'compile-failed'; project: ProjectSummary; snapshot: AuditSnapshot }
  | { phase: 'completed'; project: ProjectSummary; snapshot: AuditSnapshot; report: AuditReport }

export type AuditPhase = AuditState['phase']

export const INITIAL_AUDIT_STATE: AuditState = { phase: 'empty' }
