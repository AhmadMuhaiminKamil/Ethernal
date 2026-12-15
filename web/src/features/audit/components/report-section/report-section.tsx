import Link from 'next/link'
import { PageSection } from '@/components/layout/page-section'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { content } from '@/content/id'
import type { DownloadKind } from '../../hooks/use-audit-session'
import { countFixed } from '../../report/report-stats'
import type { AuditReport, DownloadFile } from '../../types'
import { DownloadActions } from './download-actions'
import { EmptyReport } from './empty-report'
import { FindingCard } from './finding-card'
import { ReportSummary } from './report-summary'

interface ReportSectionProps {
  report: AuditReport
  showSampleBadge: boolean
  onDownload: (kind: DownloadKind) => Promise<DownloadFile>
  onRestart: () => void
}

const { report: text } = content

/** Bagian laporan: angka ringkasan, daftar temuan, dan unduhan. Hanya memuat temuan yang terbukti. */
export function ReportSection({
  report,
  showSampleBadge,
  onDownload,
  onRestart,
}: ReportSectionProps) {
  const hasFindings = report.findings.length > 0
  const hasFixedCode = countFixed(report) > 0

  return (
    <PageSection
      id="laporan"
      title={text.title}
      titleAddon={showSampleBadge ? <Badge>{text.sampleBadge}</Badge> : undefined}
      description={text.subtitle}
      actions={<DownloadActions hasFixedCode={hasFixedCode} onDownload={onDownload} />}
    >
      {hasFindings ? (
        <>
          <ReportSummary report={report} />
          <ol className="mt-6 flex flex-col gap-3">
            {report.findings.map((finding) => (
              <FindingCard key={finding.number} finding={finding} />
            ))}
          </ol>
          {hasFixedCode ? (
            <p className="text-fg-secondary mt-4 text-[13px]">{text.originalCodeNote}</p>
          ) : null}
        </>
      ) : (
        <EmptyReport />
      )}
      <p className="text-fg-secondary mt-4 text-[13px]">
        {text.savedToHistoryPrefix}
        <Link href="/riwayat" className="hover:text-fg underline underline-offset-2">
          {text.savedToHistoryLink}
        </Link>
        {text.savedToHistorySuffix}
      </p>
      <Button className="mt-6" onClick={onRestart}>
        {text.restart}
      </Button>
    </PageSection>
  )
}
