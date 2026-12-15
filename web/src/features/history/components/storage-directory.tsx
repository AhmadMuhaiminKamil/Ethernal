import { Folder } from 'lucide-react'
import { Card } from '@/components/ui/card'
import { content } from '@/content/id'

interface StorageDirectoryProps {
  directory: string
}

const { storage } = content.history

/** Menunjukkan tempat riwayat disimpan: folder `riwayat` pada komputer pengguna, bukan server. */
export function StorageDirectory({ directory }: StorageDirectoryProps) {
  return (
    <Card className="mt-4 flex items-center gap-4 p-4">
      <span
        aria-hidden
        className="border-line bg-surface-2 text-fg-secondary flex size-9 shrink-0 items-center justify-center rounded-full border"
      >
        <Folder className="size-4" />
      </span>
      <div className="min-w-0 text-[13px]">
        <p className="text-fg-secondary">{storage.label}</p>
        <p className="mt-0.5">
          <code className="font-mono font-semibold">{directory}</code>{' '}
          <span className="text-fg-secondary">{storage.note}</span>
        </p>
      </div>
    </Card>
  )
}
