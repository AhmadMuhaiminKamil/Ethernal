import type { VulnerabilityCategory } from './constants/categories'
import type { StageId } from './constants/stages'

export type StageStatus = 'waiting' | 'running' | 'done' | 'failed'

export interface StageState {
  id: StageId
  status: StageStatus
}

/** `fixed`: kode sudah diperbaiki dan lolos uji ulang. `fix-failed`: perbaikan belum berhasil. */
export type FixStatus = 'fixed' | 'fix-failed'

export interface CodeLocation {
  file: string
  line: number
}

export interface Finding {
  number: number
  category: VulnerabilityCategory
  location: CodeLocation
  /** Alasan kode rentan, ditulis dengan bahasa yang mudah dipahami. */
  reason: string
  fixStatus: FixStatus
  /** Kode PoC yang membuktikan temuan (hanya dimuat pada berkas laporan). */
  pocCode: string
  /** Perubahan kode dalam format diff (hanya dimuat pada berkas laporan). */
  patch: string
}

export interface AuditReport {
  findings: Finding[]
}

export interface ProjectSummary {
  name: string
  solidityFileCount: number
}

export interface ProjectFile {
  /** Path relatif terhadap folder induk, mis. `token-erc20/src/Token.sol`. */
  path: string
  file: File
}

export interface ProjectSource {
  summary: ProjectSummary
  files: ProjectFile[]
}

export type AuditOutcome = 'running' | 'completed' | 'compile-failed'

export interface CategoryProgress {
  current: number
  total: number
}

/** Potret keadaan audit pada satu waktu, dikirim layanan audit ke antarmuka. */
export interface AuditSnapshot {
  stages: StageState[]
  progressPercent: number
  categoryProgress: CategoryProgress | null
  outcome: AuditOutcome
  compileError: string | null
  report: AuditReport | null
}

export interface DownloadFile {
  filename: string
  blob: Blob
}
