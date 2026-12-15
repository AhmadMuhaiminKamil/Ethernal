import { StatusIcon } from '@/components/ui/status-icon'
import { content } from '@/content/id'
import { cn } from '@/lib/cn'
import type { StageStatus } from '../../types'

interface StageItemProps {
  id: number
  name: string
  status: StageStatus
  /** Keterangan tambahan, mis. "Kategori 4 dari 10". */
  detail?: string
  isLast: boolean
}

const STATUS_TEXT_CLASSES: Record<StageStatus, string> = {
  done: 'text-success',
  running: 'text-accent',
  waiting: 'text-fg-muted',
  failed: 'text-danger',
}

export function StageItem({ id, name, status, detail, isLast }: StageItemProps) {
  return (
    <li className="relative">
      <div
        className={cn(
          'rounded-card flex flex-wrap items-center gap-x-4 gap-y-1 px-3 py-3',
          status === 'running' && 'bg-surface-2',
        )}
      >
        <StatusIcon status={status} />
        <span className="text-fg-muted w-14 shrink-0 font-mono text-xs">
          {content.progress.stageLabel(id)}
        </span>
        <span
          className={cn(
            'text-[15px]',
            status === 'running' && 'font-semibold',
            status === 'waiting' && 'text-fg-secondary',
          )}
        >
          {name}
        </span>
        {detail ? <span className="text-fg-secondary text-sm">{detail}</span> : null}
        <span className={cn('ml-auto text-sm font-medium', STATUS_TEXT_CLASSES[status])}>
          {content.progress.status[status]}
        </span>
      </div>
      {isLast ? null : (
        <span aria-hidden className="bg-line-strong absolute top-9 left-[23.5px] h-6 w-px" />
      )}
    </li>
  )
}
