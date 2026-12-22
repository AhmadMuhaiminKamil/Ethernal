import { Brain, Eye, Settings2, Wrench, type LucideIcon } from 'lucide-react'
import { content } from '@/content/id'
import { cn } from '@/lib/cn'
import type { ActivityStep } from '../../activity-groups'
import type { StepKind } from '../../types'

interface ActivityItemProps {
  step: ActivityStep
}

const KIND_STYLES: Record<StepKind, { icon: LucideIcon; className: string }> = {
  think: { icon: Brain, className: 'text-accent' },
  act: { icon: Wrench, className: 'text-warning' },
  observe: { icon: Eye, className: 'text-success' },
  system: { icon: Settings2, className: 'text-fg-muted' },
}

/** Rincian sepanjang ini langsung terlihat; yang lebih panjang dibuka dengan klik. */
const INLINE_DETAIL_CHARS = 160

function isShort(detail: string): boolean {
  return detail.length <= INLINE_DETAIL_CHARS && !detail.includes('\n')
}

export function ActivityItem({ step }: ActivityItemProps) {
  const { kind, title, detail } = step
  const { icon: Icon, className } = KIND_STYLES[kind]
  const { activity: text } = content.progress
  const detailClasses =
    'text-fg-secondary font-mono text-xs leading-relaxed break-words whitespace-pre-wrap'

  return (
    <li>
      <div className="flex gap-3 px-3 py-2">
        <Icon aria-hidden className={cn('mt-0.5 size-4 shrink-0', className)} />
        <div className="min-w-0 flex-1">
          <p className="text-sm break-words">
            <span className={cn('mr-2 font-medium', className)}>{text.kinds[kind]}</span>
            {title}
          </p>
          {detail && isShort(detail) ? <p className={cn(detailClasses, 'mt-1')}>{detail}</p> : null}
          {detail && !isShort(detail) ? (
            <details className="group mt-1">
              <summary className="text-fg-secondary hover:text-fg cursor-pointer list-none">
                <span className={cn(detailClasses, 'line-clamp-2 group-open:hidden')}>
                  {detail}
                </span>
                <span className="text-accent mt-1 inline-block text-xs group-open:hidden">
                  {text.showDetail}
                </span>
                <span className="text-accent hidden text-xs group-open:inline-block">
                  {text.hideDetail}
                </span>
              </summary>
              <pre className={cn(detailClasses, 'mt-2')}>{detail}</pre>
            </details>
          ) : null}
        </div>
      </div>
    </li>
  )
}
