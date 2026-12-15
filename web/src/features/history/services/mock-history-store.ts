import type { HistoryRecorder, RecordedAudit } from '@/features/audit/services/audit-service'
import { buildFolderName } from '../format/build-folder-name'
import { createSampleAudits } from '../fixtures/sample-history'
import type { StoredAudit } from '../types'

const STORAGE_KEY = 'ethernal.history.v1'

type StorageLike = Pick<Storage, 'getItem' | 'setItem'>

function isStoredAuditList(value: unknown): value is StoredAudit[] {
  return (
    Array.isArray(value) &&
    value.every(
      (item) => typeof item === 'object' && item !== null && 'id' in item && 'report' in item,
    )
  )
}

/**
 * Penyimpanan riwayat tiruan. Mesin Python menyimpan riwayat sebagai folder; untuk demo,
 * data disimpan di peramban (`localStorage`) atau di memori bila penyimpanan tidak tersedia.
 * Saat pertama kali dipakai, penyimpanan diisi empat audit contoh.
 */
export class MockHistoryStore implements HistoryRecorder {
  private memory: StoredAudit[] | null = null

  constructor(
    private readonly storage: StorageLike | null,
    private readonly seed: () => StoredAudit[] = createSampleAudits,
  ) {}

  /** Seluruh audit, yang terbaru lebih dulu. */
  list(): StoredAudit[] {
    return [...this.load()].sort((a, b) => b.auditedAt.localeCompare(a.auditedAt))
  }

  record({ projectName, auditedAt, report }: RecordedAudit): void {
    const audits = this.load()
    const folder = this.uniqueFolder(buildFolderName(auditedAt, projectName), audits)
    const audit: StoredAudit = {
      id: folder,
      projectName,
      folder,
      auditedAt: auditedAt.toISOString(),
      report,
    }
    this.write([audit, ...audits])
  }

  remove(id: string): void {
    this.write(this.load().filter((audit) => audit.id !== id))
  }

  private load(): StoredAudit[] {
    if (this.memory) return this.memory
    if (!this.storage) {
      this.memory = this.seed()
      return this.memory
    }

    const stored = this.readStorage()
    if (stored) return stored

    const seeded = this.seed()
    this.write(seeded)
    return seeded
  }

  private readStorage(): StoredAudit[] | null {
    try {
      const raw = this.storage?.getItem(STORAGE_KEY)
      if (!raw) return null
      const parsed: unknown = JSON.parse(raw)
      return isStoredAuditList(parsed) ? parsed : null
    } catch {
      return null
    }
  }

  private write(audits: StoredAudit[]): void {
    if (this.storage) {
      try {
        this.storage.setItem(STORAGE_KEY, JSON.stringify(audits))
        this.memory = null
        return
      } catch {
        // Penyimpanan penuh atau diblokir: simpan di memori sampai halaman ditutup.
      }
    }
    this.memory = audits
  }

  private uniqueFolder(folder: string, audits: readonly StoredAudit[]): string {
    const taken = new Set(audits.map((audit) => audit.folder))
    let candidate = folder
    for (let suffix = 2; taken.has(candidate); suffix += 1) candidate = `${folder}-${suffix}`
    return candidate
  }
}

let sharedStore: MockHistoryStore | null = null

function browserStorage(): StorageLike | null {
  try {
    return typeof window === 'undefined' ? null : window.localStorage
  } catch {
    return null
  }
}

/** Penyimpanan bersama yang dipakai layanan audit mock dan halaman riwayat. */
export function getMockHistoryStore(): MockHistoryStore {
  sharedStore ??= new MockHistoryStore(browserStorage())
  return sharedStore
}
