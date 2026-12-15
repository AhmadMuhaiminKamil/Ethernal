import { Download } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { content } from '@/content/id'
import { formatAuditTime } from '../format/format-audit-time'
import type { HistoryEntry } from '../types'

interface HistoryRowProps {
  entry: HistoryEntry
  isDisabled: boolean
  onDownload: (id: string) => void
  onRemove: (id: string) => void
}

const { history } = content

/** Satu audit pada daftar riwayat, dengan tombol Unduh dan Hapus. */
export function HistoryRow({ entry, isDisabled, onDownload, onRemove }: HistoryRowProps) {
  const { id, projectName, folder, auditedAt, foundCount, fixedCount } = entry

  const handleRemove = () => {
    if (window.confirm(history.removeConfirm(projectName))) onRemove(id)
  }

  return (
    <tr className="border-line border-t">
      <th scope="row" className="px-5 py-4 text-left font-normal">
        <span className="block font-mono text-[13px] font-semibold">{projectName}</span>
        <span className="text-fg-muted mt-1 block font-mono text-[11px]">{folder}</span>
      </th>
      <td className="text-fg-secondary px-5 py-4 whitespace-nowrap">
        {formatAuditTime(auditedAt)}
      </td>
      <td className="px-5 py-4">{foundCount}</td>
      <td className="px-5 py-4">{fixedCount}</td>
      <td className="px-5 py-4">
        <div className="flex justify-end gap-2">
          <Button
            size="sm"
            disabled={isDisabled}
            aria-label={history.downloadLabel(projectName)}
            onClick={() => onDownload(id)}
          >
            <Download className="size-3.5" aria-hidden />
            {history.download}
          </Button>
          <Button
            size="sm"
            variant="danger"
            disabled={isDisabled}
            aria-label={history.removeLabel(projectName)}
            onClick={handleRemove}
          >
            {history.remove}
          </Button>
        </div>
      </td>
    </tr>
  )
}
