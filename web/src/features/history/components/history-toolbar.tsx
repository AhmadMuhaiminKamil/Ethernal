import { Download } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { content } from '@/content/id'

interface HistoryToolbarProps {
  total: number
  showSampleBadge: boolean
  isDisabled: boolean
  onDownloadAll: () => void
}

const { history, report } = content

/** Jumlah audit tersimpan di kiri, tombol Unduh semua di kanan. */
export function HistoryToolbar({
  total,
  showSampleBadge,
  isDisabled,
  onDownloadAll,
}: HistoryToolbarProps) {
  return (
    <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
      <div className="flex flex-wrap items-center gap-3">
        <p className="text-sm">{history.count(total)}</p>
        {showSampleBadge ? <Badge>{report.sampleBadge}</Badge> : null}
      </div>
      <Button variant="primary" disabled={isDisabled || total === 0} onClick={onDownloadAll}>
        <Download className="size-4" aria-hidden />
        {history.downloadAll}
      </Button>
    </div>
  )
}
