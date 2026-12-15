import { Card } from '@/components/ui/card'
import { content } from '@/content/id'
import type { HistoryEntry } from '../types'
import { HistoryRow } from './history-row'

interface HistoryTableProps {
  entries: HistoryEntry[]
  isDisabled: boolean
  onDownload: (id: string) => void
  onRemove: (id: string) => void
}

const { columns } = content.history

const HEADER_CELL_CLASSES = 'px-5 py-3 text-left text-xs font-medium text-fg-muted'

/** Daftar audit tersimpan, dari yang terbaru. */
export function HistoryTable({ entries, isDisabled, onDownload, onRemove }: HistoryTableProps) {
  return (
    <Card className="overflow-x-auto">
      <table className="w-full min-w-[680px] border-collapse text-sm">
        <thead>
          <tr>
            <th scope="col" className={HEADER_CELL_CLASSES}>
              {columns.project}
            </th>
            <th scope="col" className={HEADER_CELL_CLASSES}>
              {columns.time}
            </th>
            <th scope="col" className={HEADER_CELL_CLASSES}>
              {columns.found}
            </th>
            <th scope="col" className={HEADER_CELL_CLASSES}>
              {columns.fixed}
            </th>
            <th scope="col" className={`${HEADER_CELL_CLASSES} text-right`}>
              {columns.actions}
            </th>
          </tr>
        </thead>
        <tbody>
          {entries.map((entry) => (
            <HistoryRow
              key={entry.id}
              entry={entry}
              isDisabled={isDisabled}
              onDownload={onDownload}
              onRemove={onRemove}
            />
          ))}
        </tbody>
      </table>
    </Card>
  )
}
