import { slugify } from '@/lib/slugify'
import { buildFixedCodeZip } from '../report/build-fixed-code-zip'
import { buildReportMarkdown } from '../report/build-report-markdown'
import type { AuditReport } from '../types'
import type { AuditDownloads } from './audit-service'

/** Unduhan yang dibuat di peramban dari data laporan, dipakai layanan mock dan pratinjau. */
export function createLocalDownloads(
  projectName: string,
  report: AuditReport,
  isSampleData: boolean,
): AuditDownloads {
  const slug = slugify(projectName)
  return {
    async reportFile() {
      const markdown = buildReportMarkdown(projectName, report, { isSampleData })
      return {
        filename: `laporan-${slug}.md`,
        blob: new Blob([markdown], { type: 'text/markdown;charset=utf-8' }),
      }
    },
    async fixedCodeFile() {
      const zip = buildFixedCodeZip(projectName, report)
      return {
        filename: `kode-diperbaiki-${slug}.zip`,
        blob: new Blob([zip as BlobPart], { type: 'application/zip' }),
      }
    },
  }
}
