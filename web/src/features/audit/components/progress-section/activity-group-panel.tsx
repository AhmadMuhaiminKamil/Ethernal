'use client'

import { ChevronDown } from 'lucide-react'
import { useId, useState } from 'react'
import { content } from '@/content/id'
import { cn } from '@/lib/cn'
import type { ActivityGroup } from '../../activity-groups'
import { ActivityLog } from './activity-log'

interface ActivityGroupPanelProps {
  group: ActivityGroup
  title: string
  isRunning: boolean
  liveThought: string | null
}

/** Satu kategori, dugaan, atau temuan. Terbuka sendiri selama berjalan, lalu menutup. */
export function ActivityGroupPanel({
  group,
  title,
  isRunning,
  liveThought,
}: ActivityGroupPanelProps) {
  const [choice, setChoice] = useState<boolean | null>(null)
  const panelId = useId()
  const isOpen = choice ?? isRunning
  const { activity: text } = content.progress
  // Langkah terakhir selalu berisi hasil kelompok, mis. "No suspicions".
  const outcome = isRunning ? text.running : group.steps.at(-1)?.title

  return (
    <li className="border-line border-t first:border-t-0">
      <button
        type="button"
        aria-expanded={isOpen}
        aria-controls={panelId}
        onClick={() => setChoice(!isOpen)}
        className="hover:bg-surface-2 flex w-full items-center gap-3 px-3 py-2.5 text-left"
      >
        <ChevronDown
          aria-hidden
          className={cn(
            'text-fg-muted size-4 shrink-0 transition-transform',
            !isOpen && '-rotate-90',
          )}
        />
        <span className="min-w-0 flex-1 sm:flex sm:items-baseline sm:gap-4">
          <span className={cn('block text-sm break-words', isRunning && 'font-semibold')}>
            {title}
          </span>
          <span
            className={cn(
              'block text-xs sm:ml-auto sm:text-right',
              isRunning ? 'text-accent font-medium' : 'text-fg-secondary',
            )}
          >
            {outcome}
          </span>
        </span>
      </button>
      <div id={panelId} hidden={!isOpen} className="bg-canvas border-line border-t">
        {group.detail ? (
          <p className="text-fg-muted px-4 pt-3 font-mono text-xs break-words">{group.detail}</p>
        ) : null}
        {isOpen ? (
          <ActivityLog label={title} steps={group.steps} liveThought={liveThought} />
        ) : null}
      </div>
    </li>
  )
}
