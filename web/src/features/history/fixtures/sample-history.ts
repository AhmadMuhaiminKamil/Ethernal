import { SAMPLE_REPORT } from '@/features/audit/fixtures/sample-report'
import type { AuditReport } from '@/features/audit/types'
import { buildFolderName } from '../format/build-folder-name'
import type { StoredAudit } from '../types'

/** Mengambil temuan contoh tertentu (nomor dimulai dari 1) menjadi laporan baru bernomor ulang. */
function reportOf(...sampleNumbers: number[]): AuditReport {
  const findings = SAMPLE_REPORT.findings
    .filter(({ number }) => sampleNumbers.includes(number))
    .map((finding, index) => ({ ...finding, number: index + 1 }))
  return { findings }
}

function sampleAudit(date: Date, projectName: string, report: AuditReport): StoredAudit {
  const folder = buildFolderName(date, projectName)
  return { id: folder, projectName, folder, auditedAt: date.toISOString(), report }
}

/** Empat audit contoh yang sama dengan Gambar 3.6 pada laporan. */
export function createSampleAudits(): StoredAudit[] {
  return [
    sampleAudit(new Date(2026, 11, 2, 14, 32), 'token-erc20-uji', SAMPLE_REPORT),
    sampleAudit(new Date(2026, 11, 1, 9, 15), 'vault-staking', reportOf(2)),
    sampleAudit(new Date(2026, 10, 28, 20, 47), 'lending-pool', reportOf(1, 2)),
    sampleAudit(new Date(2026, 10, 25, 16, 3), 'governance-token', reportOf()),
  ]
}
