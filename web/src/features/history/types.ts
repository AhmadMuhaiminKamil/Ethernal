import type { AuditReport } from '@/features/audit/types'

/** Satu baris pada daftar riwayat. */
export interface HistoryEntry {
  id: string
  projectName: string
  /** Lokasi subfolder audit, mis. `riwayat/2026-12-02_1432_token-erc20-uji`. */
  folder: string
  /** Waktu audit dalam format ISO 8601. */
  auditedAt: string
  foundCount: number
  fixedCount: number
}

export interface HistoryListing {
  /** Direktori penyimpanan riwayat pada komputer pengguna. */
  directory: string
  /** Diurutkan dari yang terbaru. */
  entries: HistoryEntry[]
}

/** Audit lengkap yang disimpan layanan mock (mesin Python menyimpannya sebagai berkas). */
export interface StoredAudit {
  id: string
  projectName: string
  folder: string
  auditedAt: string
  report: AuditReport
}
