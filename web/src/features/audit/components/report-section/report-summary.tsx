import { Card } from '@/components/ui/card'
import { content } from '@/content/id'
import { countFixed, countFound } from '../../report/report-stats'
import type { AuditReport } from '../../types'

interface ReportSummaryProps {
  report: AuditReport
}

const { report: text } = content

/** Dua angka utama laporan dan catatan cara menghitungnya. */
export function ReportSummary({ report }: ReportSummaryProps) {
  const found = countFound(report)

  return (
    <div>
      <div className="grid gap-4 sm:grid-cols-2">
        <Card className="p-6">
          <p className="text-fg-secondary text-sm">{text.found}</p>
          <p className="mt-2 text-[40px] leading-none font-semibold">{found}</p>
        </Card>
        <Card className="p-6">
          <p className="text-fg-secondary text-sm">{text.fixed}</p>
          <p className="mt-2 flex items-baseline gap-3">
            <span className="text-[40px] leading-none font-semibold">{countFixed(report)}</span>
            <span className="text-fg-secondary text-sm">{text.fixedOutOf(found)}</span>
          </p>
        </Card>
      </div>
      <p className="text-fg-secondary mt-3 text-[13px]">{text.notCountedNote}</p>
    </div>
  )
}
