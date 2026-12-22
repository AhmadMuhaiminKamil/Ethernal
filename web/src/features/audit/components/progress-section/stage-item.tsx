'use client'

import { ChevronDown } from 'lucide-react'
import { useId, useState, type ReactNode } from 'react'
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
  /** Kotak aktivitas tahap ini. Bila ada, baris tahap dapat dibuka dan ditutup. */
  children?: ReactNode
}

const STATUS_TEXT_CLASSES: Record<StageStatus, string> = {
  done: 'text-success',
  running: 'text-accent',
  waiting: 'text-fg-muted',
  failed: 'text-danger',
}

export function StageItem({ id, name, status, detail, isLast, children }: StageItemProps) {
  // `null` berarti pengguna belum memilih: tahap yang berjalan atau gagal terbuka sendiri.
  const [choice, setChoice] = useState<boolean | null>(null)
  const panelId = useId()
  const hasPanel = Boolean(children)
  const isOpen = hasPanel && (choice ?? (status === 'running' || status === 'failed'))

  const row = (
    <>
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
      <span className="ml-auto flex items-center gap-3">
        <span className={cn('text-sm font-medium', STATUS_TEXT_CLASSES[status])}>
          {content.progress.status[status]}
        </span>
        <ChevronDown
          aria-hidden
          className={cn(
            'text-fg-muted size-4 shrink-0 transition-transform',
            !isOpen && '-rotate-90',
            !hasPanel && 'invisible',
          )}
        />
      </span>
    </>
  )
  const rowClasses = cn(
    'rounded-card flex w-full flex-wrap items-center gap-x-4 gap-y-1 px-3 py-3 text-left',
    status === 'running' && 'bg-surface-2',
  )

  return (
    <li className="relative">
      {hasPanel ? (
        <button
          type="button"
          aria-expanded={isOpen}
          aria-controls={panelId}
          onClick={() => setChoice(!isOpen)}
          className={cn(rowClasses, 'hover:bg-surface-2')}
        >
          {row}
        </button>
      ) : (
        <div className={rowClasses}>{row}</div>
      )}
      {isLast ? null : (
        <span
          aria-hidden
          className="bg-line-strong absolute top-9 -bottom-3 left-[23.5px] hidden w-px sm:block"
        />
      )}
      {hasPanel ? (
        <div id={panelId} hidden={!isOpen} className="pt-1 pb-4 sm:pr-1 sm:pl-12">
          {isOpen ? children : null}
        </div>
      ) : null}
    </li>
  )
}
