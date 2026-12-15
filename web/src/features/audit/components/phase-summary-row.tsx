import { Check, ChevronDown } from 'lucide-react'
import type { ReactNode } from 'react'
import { Card } from '@/components/ui/card'
import { cn } from '@/lib/cn'

interface PhaseSummaryRowProps {
  title: string
  /** Ringkasan satu baris di samping judul. */
  summary: ReactNode
  isExpanded: boolean
  onToggle: () => void
  /** Isi lengkap yang tampil saat baris dibuka. */
  children: ReactNode
}

/** Bagian yang sudah selesai, diciutkan menjadi satu baris yang dapat dibuka kembali. */
export function PhaseSummaryRow({
  title,
  summary,
  isExpanded,
  onToggle,
  children,
}: PhaseSummaryRowProps) {
  return (
    <Card className="overflow-hidden">
      <button
        type="button"
        onClick={onToggle}
        aria-expanded={isExpanded}
        className="hover:bg-surface-2/60 flex w-full flex-wrap items-center gap-x-4 gap-y-2 px-5 py-5 text-left transition-colors"
      >
        <span
          aria-hidden
          className="bg-success/15 text-success flex size-5 shrink-0 items-center justify-center rounded-full"
        >
          <Check className="size-3" strokeWidth={3} />
        </span>
        <span className="shrink-0 text-[15px] font-semibold">{title}</span>
        {/* Di layar sempit ringkasan turun ke baris sendiri di bawah judul. */}
        <span className="text-fg-secondary order-last flex min-w-0 basis-full flex-wrap items-center gap-x-3 gap-y-1 text-sm sm:order-none sm:flex-1 sm:basis-0">
          {summary}
        </span>
        <ChevronDown
          aria-hidden
          className={cn(
            'text-fg-muted ml-auto size-4 shrink-0 transition-transform sm:ml-0',
            isExpanded && 'rotate-180',
          )}
        />
      </button>
      {isExpanded ? <div className="border-line border-t p-6">{children}</div> : null}
    </Card>
  )
}
