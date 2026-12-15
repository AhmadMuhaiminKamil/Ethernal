import { ShieldCheck } from 'lucide-react'
import { Card } from '@/components/ui/card'
import { content } from '@/content/id'

const { empty } = content.report

/** Tampilan saat audit selesai tanpa kerentanan yang terbukti. */
export function EmptyReport() {
  return (
    <Card className="flex items-start gap-4 p-6">
      <ShieldCheck className="text-success mt-0.5 size-6 shrink-0" aria-hidden />
      <div>
        <p className="text-[15px] font-semibold">{empty.title}</p>
        <p className="text-fg-secondary mt-1 text-sm">{empty.description}</p>
      </div>
    </Card>
  )
}
