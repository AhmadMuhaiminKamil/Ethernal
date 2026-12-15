import { Card } from '@/components/ui/card'
import { CodeChip } from '@/components/ui/code-chip'
import { content } from '@/content/id'
import type { Finding } from '../../types'
import { FixStatusBadge } from './fix-status-badge'

interface FindingCardProps {
  finding: Finding
}

const { report } = content

/** Satu temuan: nomor, kategori, lokasi kode, alasan, dan status perbaikan. */
export function FindingCard({ finding }: FindingCardProps) {
  const { number, category, location, reason, fixStatus } = finding

  return (
    <li>
      <Card className="flex gap-4 p-6">
        <span className="text-fg-muted w-5 shrink-0 pt-1 font-mono text-xs">
          {report.findingNumber(number)}
        </span>
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <h3 className="text-lg leading-snug font-semibold">{category}</h3>
            <FixStatusBadge status={fixStatus} />
          </div>
          <div className="mt-3">
            <CodeChip
              value={`${location.file}:${location.line}`}
              copyLabel={report.copyLocation}
              copiedLabel={report.locationCopied}
            />
          </div>
          <p className="text-fg-secondary mt-3 text-[15px] leading-relaxed">{reason}</p>
        </div>
      </Card>
    </li>
  )
}
