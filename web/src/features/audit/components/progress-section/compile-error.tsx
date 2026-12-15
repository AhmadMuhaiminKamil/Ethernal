import { XCircle } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { content } from '@/content/id'

interface CompileErrorProps {
  message: string
  onRetry: () => void
}

const { compileError } = content.progress

/** Pesan saat proyek gagal dikompilasi: pemeriksaan berhenti dan laporan tidak disusun. */
export function CompileError({ message, onRetry }: CompileErrorProps) {
  return (
    <Card role="alert" className="border-danger/40 bg-danger/5 mt-4 p-6">
      <div className="flex items-start gap-3">
        <XCircle className="text-danger mt-0.5 size-5 shrink-0" aria-hidden />
        <div className="min-w-0 flex-1">
          <h3 className="text-[15px] font-semibold">{compileError.title}</h3>
          <p className="text-fg-secondary mt-1 text-sm">{compileError.description}</p>
          <p className="text-fg-muted mt-4 text-xs">{compileError.messageLabel}</p>
          <pre className="rounded-control border-line bg-canvas mt-2 overflow-x-auto border p-4 font-mono text-xs leading-relaxed">
            {message}
          </pre>
          <Button className="mt-4" onClick={onRetry}>
            {compileError.retry}
          </Button>
        </div>
      </div>
    </Card>
  )
}
