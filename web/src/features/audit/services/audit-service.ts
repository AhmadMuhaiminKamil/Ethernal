import type { AuditReport, AuditSnapshot, DownloadFile, ProjectSource } from '../types'

export interface RecordedAudit {
  projectName: string
  auditedAt: Date
  report: AuditReport
}

/**
 * Menyimpan audit yang selesai ke riwayat. Hanya dipakai layanan mock; pada layanan http
 * mesin Python menyimpan riwayatnya sendiri.
 */
export interface HistoryRecorder {
  record(audit: RecordedAudit): void
}

export interface AuditListener {
  onSnapshot(snapshot: AuditSnapshot): void
  /** Layanan tidak dapat dihubungi atau gagal di luar proses audit itu sendiri. */
  onError(message: string): void
}

export interface AuditDownloads {
  /** Berkas laporan Markdown. */
  reportFile(): Promise<DownloadFile>
  /** Arsip salinan kode yang sudah diperbaiki. */
  fixedCodeFile(): Promise<DownloadFile>
}

export interface AuditRun extends AuditDownloads {
  cancel(): void
}

/** Kontrak antara antarmuka dan mesin audit. Implementasi: mock (data contoh) dan http (Python). */
export interface AuditService {
  /** `true` bila hasilnya data contoh, sehingga antarmuka menandainya. */
  readonly isSampleData: boolean
  startAudit(source: ProjectSource, listener: AuditListener): AuditRun
}
