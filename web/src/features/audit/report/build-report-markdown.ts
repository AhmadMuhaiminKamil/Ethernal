import { content } from '@/content/id'
import type { AuditReport, Finding } from '../types'
import { countFixed, countFound } from './report-stats'

const text = content.reportFile

function renderFinding(finding: Finding): string {
  const { number, category, location, fixStatus, reason, pocCode, patch } = finding
  return [
    `### ${content.report.findingNumber(number)} ${category}`,
    '',
    `- ${text.categoryLabel}: ${category}`,
    `- ${text.locationLabel}: \`${location.file}:${location.line}\``,
    `- ${text.statusLabel}: ${content.report.fixStatus[fixStatus]}`,
    '',
    `${text.reasonLabel}: ${reason}`,
    '',
    `#### ${text.pocHeading}`,
    '',
    '```solidity',
    pocCode,
    '```',
    '',
    `#### ${text.patchHeading}`,
    '',
    '```diff',
    patch,
    '```',
  ].join('\n')
}

/**
 * Menyusun berkas laporan Markdown: seluruh isi laporan beserta kode PoC dan
 * perubahan kode pada setiap temuan (subbab 3.2.6 pada laporan).
 */
export function buildReportMarkdown(
  projectName: string,
  report: AuditReport,
  options: { isSampleData: boolean },
): string {
  const header = [
    `# ${text.title(projectName)}`,
    '',
    ...(options.isSampleData ? [`> ${text.sampleNotice}`, ''] : []),
    `## ${text.summaryHeading}`,
    '',
    `- ${text.foundLine(countFound(report))}`,
    `- ${text.fixedLine(countFixed(report))}`,
    '',
    `## ${text.findingsHeading}`,
    '',
  ]
  const body =
    report.findings.length > 0 ? report.findings.map(renderFinding).join('\n\n') : text.noFindings

  return `${header.join('\n')}\n${body}\n`
}
