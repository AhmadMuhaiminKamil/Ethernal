import { content } from '@/content/id'

interface LiveThoughtProps {
  text: string
}

/** Teks yang sedang ditulis LLM. Kosong berarti permintaan terkirim dan jawaban belum tiba. */
export function LiveThought({ text }: LiveThoughtProps) {
  const { activity } = content.progress
  return (
    <div className="bg-surface-2 rounded-control mt-1 flex gap-3 px-3 py-3">
      <span aria-hidden className="animate-running bg-accent mt-1.5 size-2 shrink-0 rounded-full" />
      <div className="min-w-0">
        <p className="text-accent text-sm font-medium">
          {text ? activity.writing : activity.waiting}
        </p>
        {text ? (
          <p className="text-fg-secondary mt-1 font-mono text-xs leading-relaxed break-words whitespace-pre-wrap">
            {text}
          </p>
        ) : null}
      </div>
    </div>
  )
}
