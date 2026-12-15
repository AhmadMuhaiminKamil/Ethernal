import type { AuditReport } from '../types'

/** Jumlah kerentanan yang ditemukan, yaitu semua temuan yang terbukti oleh PoC. */
export function countFound(report: AuditReport): number {
  return report.findings.length
}

/** Hanya temuan berstatus `fixed` yang dihitung sebagai sudah diperbaiki. */
export function countFixed(report: AuditReport): number {
  return report.findings.filter((finding) => finding.fixStatus === 'fixed').length
}
