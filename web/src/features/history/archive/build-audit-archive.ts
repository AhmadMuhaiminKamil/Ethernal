import { strToU8, zipSync } from 'fflate'
import { buildReportMarkdown } from '@/features/audit/report/build-report-markdown'
import { fixedPatchEntries } from '@/features/audit/report/build-fixed-code-zip'
import { countFixed, countFound } from '@/features/audit/report/report-stats'
import { slugify } from '@/lib/slugify'
import type { StoredAudit } from '../types'

interface ArchiveOptions {
  isSampleData: boolean
}

/**
 * Isi satu subfolder audit: laporan Markdown, perubahan kode, dan ringkasan JSON.
 * `prefix` menempatkan isinya di dalam subfolder pada arsip gabungan.
 */
function auditEntries(
  audit: StoredAudit,
  { isSampleData }: ArchiveOptions,
  prefix: string,
): Record<string, Uint8Array> {
  const entries: Record<string, Uint8Array> = {}
  const markdown = buildReportMarkdown(audit.projectName, audit.report, { isSampleData })
  entries[`${prefix}laporan-${slugify(audit.projectName)}.md`] = strToU8(markdown)

  for (const [name, data] of Object.entries(fixedPatchEntries(audit.report))) {
    entries[`${prefix}${name}`] = data
  }

  const summary = {
    projectName: audit.projectName,
    auditedAt: audit.auditedAt,
    foundCount: countFound(audit.report),
    fixedCount: countFixed(audit.report),
  }
  entries[`${prefix}ringkasan.json`] = strToU8(`${JSON.stringify(summary, null, 2)}\n`)
  return entries
}

/** Satu audit dalam satu berkas ZIP (tombol Unduh pada setiap baris). */
export function buildAuditArchive(audit: StoredAudit, options: ArchiveOptions): Uint8Array {
  return zipSync(auditEntries(audit, options, ''))
}

/** Seluruh audit dalam satu berkas ZIP, masing-masing di subfoldernya (tombol Unduh semua). */
export function buildAllAuditsArchive(
  audits: readonly StoredAudit[],
  options: ArchiveOptions,
): Uint8Array {
  const entries = audits.reduce<Record<string, Uint8Array>>(
    (all, audit) => ({ ...all, ...auditEntries(audit, options, `${audit.folder}/`) }),
    {},
  )
  return zipSync(entries)
}
