import { INITIAL_RUNNING_SNAPSHOT } from '../snapshot'
import type { AuditSnapshot, ProjectSummary } from '../types'
import { INITIAL_AUDIT_STATE, type AuditState } from './audit-state'

export type AuditAction =
  | { type: 'project-selected'; project: ProjectSummary }
  | { type: 'project-rejected'; message: string }
  | { type: 'audit-started' }
  | { type: 'snapshot-received'; snapshot: AuditSnapshot }
  | { type: 'audit-failed'; message: string }
  | { type: 'reset' }

function isAuditInProgress(state: AuditState): boolean {
  return state.phase === 'running' || state.phase === 'completed'
}

function applySnapshot(state: AuditState, snapshot: AuditSnapshot): AuditState {
  if (state.phase !== 'running') return state

  const { project } = state
  if (snapshot.outcome === 'compile-failed') return { phase: 'compile-failed', project, snapshot }
  if (snapshot.outcome === 'completed' && snapshot.report) {
    return { phase: 'completed', project, snapshot, report: snapshot.report }
  }
  return { phase: 'running', project, snapshot }
}

export function auditReducer(state: AuditState, action: AuditAction): AuditState {
  switch (action.type) {
    case 'project-selected':
      // Proyek baru tidak boleh menimpa audit yang sedang berjalan atau sudah selesai.
      return isAuditInProgress(state)
        ? state
        : { phase: 'ready', project: action.project, error: null }

    case 'project-rejected':
      return isAuditInProgress(state) ? state : { phase: 'upload-error', message: action.message }

    case 'audit-started':
      return state.phase === 'ready'
        ? { phase: 'running', project: state.project, snapshot: INITIAL_RUNNING_SNAPSHOT }
        : state

    case 'snapshot-received':
      return applySnapshot(state, action.snapshot)

    case 'audit-failed':
      return state.phase === 'running'
        ? { phase: 'ready', project: state.project, error: action.message }
        : state

    case 'reset':
      return INITIAL_AUDIT_STATE
  }
}
