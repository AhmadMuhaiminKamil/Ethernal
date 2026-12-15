import { ProgressBar } from '@/components/ui/progress-bar'
import { content } from '@/content/id'

interface OverallProgressProps {
  percent: number
}

export function OverallProgress({ percent }: OverallProgressProps) {
  return (
    <div>
      <div className="mb-2 flex items-center justify-between text-sm">
        <span className="text-fg-secondary">{content.progress.overall}</span>
        <span className="font-mono text-[13px]">{percent}%</span>
      </div>
      <ProgressBar value={percent} label={content.progress.overall} />
    </div>
  )
}
