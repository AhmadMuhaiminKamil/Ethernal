import type { DownloadFile } from '@/features/audit/types'
import type { HistoryListing } from '../types'

/** Kontrak antara halaman riwayat dan penyimpanan riwayat (mock di peramban, atau mesin Python). */
export interface HistoryService {
  /** `true` bila isinya data contoh, sehingga antarmuka menandainya. */
  readonly isSampleData: boolean
  list(): Promise<HistoryListing>
  remove(id: string): Promise<void>
  /** Laporan Markdown dan kode yang sudah diperbaiki dari satu audit, dalam satu berkas ZIP. */
  downloadEntry(id: string): Promise<DownloadFile>
  /** Seluruh audit dalam satu berkas ZIP. */
  downloadAll(): Promise<DownloadFile>
}
