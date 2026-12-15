import type { DownloadFile } from '@/features/audit/types'
import { buildAllAuditsArchive, buildAuditArchive } from '../archive/build-audit-archive'
import { HISTORY_DIRECTORY } from '../constants'
import type { HistoryListing } from '../types'
import type { HistoryService } from './history-service'
import type { MockHistoryStore } from './mock-history-store'
import { toHistoryEntry } from './to-history-entry'

const ARCHIVE_OPTIONS = { isSampleData: true }

function zipFile(filename: string, data: Uint8Array): DownloadFile {
  return { filename, blob: new Blob([data as BlobPart], { type: 'application/zip' }) }
}

/** Layanan riwayat tiruan di atas penyimpanan peramban. */
export class MockHistoryService implements HistoryService {
  readonly isSampleData = true

  private readonly store: MockHistoryStore

  constructor(store: MockHistoryStore) {
    this.store = store
  }

  async list(): Promise<HistoryListing> {
    return { directory: HISTORY_DIRECTORY, entries: this.store.list().map(toHistoryEntry) }
  }

  async remove(id: string): Promise<void> {
    this.store.remove(id)
  }

  async downloadEntry(id: string): Promise<DownloadFile> {
    const audit = this.store.list().find((candidate) => candidate.id === id)
    if (!audit) throw new Error('Audit tidak ditemukan')

    const folderName = audit.folder.split('/').at(-1) ?? audit.id
    return zipFile(`${folderName}.zip`, buildAuditArchive(audit, ARCHIVE_OPTIONS))
  }

  async downloadAll(): Promise<DownloadFile> {
    return zipFile(
      'riwayat-ethernal.zip',
      buildAllAuditsArchive(this.store.list(), ARCHIVE_OPTIONS),
    )
  }
}
