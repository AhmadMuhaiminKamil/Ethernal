'use client'

import { useCallback, useEffect, useReducer, useRef } from 'react'
import { content } from '@/content/id'
import { ProjectInspectionError, inspectProject } from '../project/inspect-project'
import type { AuditDownloads, AuditRun, AuditService } from '../services/audit-service'
import { createLocalDownloads } from '../services/local-downloads'
import { auditReducer } from '../state/audit-reducer'
import { INITIAL_AUDIT_STATE, type AuditState } from '../state/audit-state'
import type { DownloadFile, ProjectFile, ProjectSource } from '../types'

export type DownloadKind = 'report' | 'fixed-code'

interface UseAuditSessionOptions {
  service: AuditService
  initialState: AuditState | null
}

function inspectionMessage(error: unknown): string {
  const { errors } = content.upload
  return error instanceof ProjectInspectionError && error.code === 'no-solidity'
    ? errors.noSolidity
    : errors.unreadable
}

/** Mengelola satu sesi audit: memilih proyek, menjalankan layanan, dan menyediakan unduhan. */
export function useAuditSession({ service, initialState }: UseAuditSessionOptions) {
  const [state, dispatch] = useReducer(auditReducer, initialState ?? INITIAL_AUDIT_STATE)
  const sourceRef = useRef<ProjectSource | null>(null)
  const runRef = useRef<AuditRun | null>(null)

  useEffect(() => () => runRef.current?.cancel(), [])

  const selectProject = useCallback((files: ProjectFile[]) => {
    try {
      const summary = inspectProject(files)
      sourceRef.current = { summary, files }
      dispatch({ type: 'project-selected', project: summary })
    } catch (error) {
      sourceRef.current = null
      dispatch({ type: 'project-rejected', message: inspectionMessage(error) })
    }
  }, [])

  const rejectProject = useCallback(() => {
    dispatch({ type: 'project-rejected', message: content.upload.errors.unreadable })
  }, [])

  const startAudit = useCallback(() => {
    if (state.phase !== 'ready') return

    // Tanpa berkas (keadaan pratinjau) layanan tetap dapat berjalan dengan ringkasan proyek.
    const source = sourceRef.current ?? { summary: state.project, files: [] }
    dispatch({ type: 'audit-started' })
    runRef.current = service.startAudit(source, {
      onSnapshot: (snapshot) => dispatch({ type: 'snapshot-received', snapshot }),
      onError: (message) => dispatch({ type: 'audit-failed', message }),
    })
  }, [service, state])

  const reset = useCallback(() => {
    runRef.current?.cancel()
    runRef.current = null
    sourceRef.current = null
    dispatch({ type: 'reset' })
  }, [])

  const downloadFile = useCallback(
    async (kind: DownloadKind): Promise<DownloadFile> => {
      const downloads: AuditDownloads | null =
        runRef.current ??
        (state.phase === 'completed'
          ? createLocalDownloads(state.project.name, state.report, service.isSampleData)
          : null)
      if (!downloads) throw new Error('Belum ada laporan untuk diunduh')
      return kind === 'report' ? downloads.reportFile() : downloads.fixedCodeFile()
    },
    [service, state],
  )

  return { state, selectProject, rejectProject, startAudit, reset, downloadFile }
}
