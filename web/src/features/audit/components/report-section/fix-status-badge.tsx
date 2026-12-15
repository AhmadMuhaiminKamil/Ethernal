import { AlertCircle, Check } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { content } from '@/content/id'
import type { FixStatus } from '../../types'

interface FixStatusBadgeProps {
  status: FixStatus
}

export function FixStatusBadge({ status }: FixStatusBadgeProps) {
  const label = content.report.fixStatus[status]

  return status === 'fixed' ? (
    <Badge tone="success">
      <Check className="size-3" strokeWidth={3} aria-hidden />
      {label}
    </Badge>
  ) : (
    <Badge tone="warning">
      <AlertCircle className="size-3" aria-hidden />
      {label}
    </Badge>
  )
}
