import Link from 'next/link'
import { Card } from '@/components/ui/card'
import { content } from '@/content/id'

const { empty } = content.history

/** Tampilan saat belum ada audit yang tersimpan. */
export function EmptyHistory() {
  return (
    <Card className="p-8 text-center">
      <p className="text-[15px] font-semibold">{empty.title}</p>
      <p className="text-fg-secondary mt-1 text-sm">{empty.description}</p>
      <Link
        href="/"
        className="rounded-control border-line-strong bg-surface-2 hover:bg-line mt-4 inline-flex h-10 items-center border px-4 text-sm font-semibold transition-colors"
      >
        {empty.startAudit}
      </Link>
    </Card>
  )
}
