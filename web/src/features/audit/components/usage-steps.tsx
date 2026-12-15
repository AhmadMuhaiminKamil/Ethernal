import { content } from '@/content/id'
import { Card } from '@/components/ui/card'

/** Petunjuk penggunaan dalam tiga langkah. */
export function UsageSteps() {
  return (
    <ol className="mt-10 grid gap-4 md:grid-cols-3">
      {content.hero.steps.map((step, index) => (
        <li key={step}>
          <Card className="flex h-full items-start gap-4 p-5">
            <span
              aria-hidden
              className="border-line-strong bg-surface-2 text-fg-secondary flex size-6 shrink-0 items-center justify-center rounded-full border font-mono text-xs"
            >
              {index + 1}
            </span>
            <p className="text-[15px] leading-snug">{step}</p>
          </Card>
        </li>
      ))}
    </ol>
  )
}
