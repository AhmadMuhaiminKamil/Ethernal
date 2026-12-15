import { Check, X } from 'lucide-react'
import { cn } from '@/lib/cn'
import type { StageStatus } from '@/features/audit/types'

interface StatusIconProps {
  status: StageStatus
  className?: string
}

/** Penanda status berbentuk lingkaran. Ikon dan bentuknya berbeda per status, bukan hanya warna. */
export function StatusIcon({ status, className }: StatusIconProps) {
  const shared = 'flex size-6 shrink-0 items-center justify-center rounded-full border-2'

  switch (status) {
    case 'done':
      return (
        <span
          aria-hidden
          className={cn(shared, 'border-success bg-success/15 text-success', className)}
        >
          <Check className="size-3.5" strokeWidth={3} />
        </span>
      )
    case 'failed':
      return (
        <span
          aria-hidden
          className={cn(shared, 'border-danger bg-danger/15 text-danger', className)}
        >
          <X className="size-3.5" strokeWidth={3} />
        </span>
      )
    case 'running':
      return (
        <span
          aria-hidden
          className={cn(shared, 'animate-running border-accent bg-accent/10', className)}
        >
          <span className="bg-accent size-2 rounded-full" />
        </span>
      )
    case 'waiting':
      return <span aria-hidden className={cn(shared, 'border-line-strong', className)} />
  }
}
