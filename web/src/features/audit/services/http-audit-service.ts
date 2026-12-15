import { zip } from 'fflate'
import { fetchDownload } from '@/lib/fetch-download'
import { responseError } from '@/lib/response-error'
import type { AuditSnapshot, ProjectSource } from '../types'
import type { AuditListener, AuditRun, AuditService } from './audit-service'

const API_BASE = '/api/audits'
const POLL_INTERVAL_MS = 1500

async function zipProject(source: ProjectSource): Promise<Uint8Array> {
  const entries: Record<string, Uint8Array> = {}
  for (const { path, file } of source.files) {
    entries[path] = new Uint8Array(await file.arrayBuffer())
  }
  return new Promise((resolve, reject) => {
    zip(entries, (error, data) => (error ? reject(error) : resolve(data)))
  })
}

async function uploadProject(source: ProjectSource, signal: AbortSignal): Promise<string> {
  const form = new FormData()
  form.set('projectName', source.summary.name)
  form.set(
    'project',
    new Blob([(await zipProject(source)) as BlobPart], { type: 'application/zip' }),
    'project.zip',
  )
  const response = await fetch(API_BASE, { method: 'POST', body: form, signal })
  if (!response.ok) throw await responseError(response, 'Unggahan ditolak')
  const { id } = (await response.json()) as { id: string }
  return id
}

async function fetchSnapshot(id: string, signal: AbortSignal): Promise<AuditSnapshot> {
  const response = await fetch(`${API_BASE}/${id}`, { signal })
  if (!response.ok) throw await responseError(response, 'Status audit tidak tersedia')
  return (await response.json()) as AuditSnapshot
}

/** Layanan audit sungguhan: berbicara dengan mesin Python lewat route `/api/audits`. */
export class HttpAuditService implements AuditService {
  readonly isSampleData = false

  startAudit(source: ProjectSource, listener: AuditListener): AuditRun {
    const controller = new AbortController()
    let auditId: string | null = null

    const poll = async (id: string): Promise<void> => {
      const snapshot = await fetchSnapshot(id, controller.signal)
      listener.onSnapshot(snapshot)
      if (snapshot.outcome !== 'running') return
      await new Promise((resolve) => setTimeout(resolve, POLL_INTERVAL_MS))
      await poll(id)
    }

    const run = async (): Promise<void> => {
      auditId = await uploadProject(source, controller.signal)
      await poll(auditId)
    }

    run().catch((error: unknown) => {
      if (controller.signal.aborted) return
      listener.onError(
        error instanceof Error ? error.message : 'Layanan audit tidak dapat dihubungi.',
      )
    })

    const requireId = (): string => {
      if (!auditId) throw new Error('Audit belum dimulai')
      return auditId
    }

    return {
      cancel: () => controller.abort(),
      reportFile: () => fetchDownload(`${API_BASE}/${requireId()}/report`, 'laporan.md'),
      fixedCodeFile: () =>
        fetchDownload(`${API_BASE}/${requireId()}/fixed-code`, 'kode-diperbaiki.zip'),
    }
  }
}
