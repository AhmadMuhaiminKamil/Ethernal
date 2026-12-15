import { countFixed, countFound } from '@/features/audit/report/report-stats'
import type { HistoryEntry, StoredAudit } from '../types'

export function toHistoryEntry(audit: StoredAudit): HistoryEntry {
  return {
    id: audit.id,
    projectName: audit.projectName,
    folder: audit.folder,
    auditedAt: audit.auditedAt,
    foundCount: countFound(audit.report),
    fixedCount: countFixed(audit.report),
  }
}
