import { PageSection } from '@/components/layout/page-section'
import { Card } from '@/components/ui/card'
import { ProgressBar } from '@/components/ui/progress-bar'
import { content } from '@/content/id'
import { STAGE_COUNT } from '../../constants/stages'
import type { AuditSnapshot } from '../../types'
import { PhaseSummaryRow } from '../phase-summary-row'
import { CompileError } from './compile-error'
import { ProgressDetails } from './progress-details'

interface ProgressSectionProps {
  snapshot: AuditSnapshot
  /** `true` setelah audit selesai: bagian diciutkan menjadi satu baris. */
  isCollapsed: boolean
  isExpanded: boolean
  onToggleExpanded: () => void
  onRetry: () => void
}

function countDoneStages(snapshot: AuditSnapshot): number {
  return snapshot.stages.filter(({ status }) => status === 'done').length
}

export function ProgressSection({
  snapshot,
  isCollapsed,
  isExpanded,
  onToggleExpanded,
  onRetry,
}: ProgressSectionProps) {
  if (isCollapsed) {
    return (
      <div id="proses" className="mt-3">
        <PhaseSummaryRow
          title={content.progress.title}
          summary={
            <>
              <span>
                {content.progress.collapsedSummary(countDoneStages(snapshot), STAGE_COUNT)}
              </span>
              <ProgressBar
                value={snapshot.progressPercent}
                label={content.progress.overall}
                tone="success"
                className="ml-auto w-40"
              />
              <span className="text-fg-secondary font-mono text-xs">
                {snapshot.progressPercent}%
              </span>
            </>
          }
          isExpanded={isExpanded}
          onToggle={onToggleExpanded}
        >
          <ProgressDetails snapshot={snapshot} />
        </PhaseSummaryRow>
      </div>
    )
  }

  return (
    <PageSection id="proses" title={content.progress.title}>
      <Card className="p-6">
        <ProgressDetails snapshot={snapshot} />
      </Card>
      {snapshot.outcome === 'compile-failed' && snapshot.compileError ? (
        <CompileError message={snapshot.compileError} onRetry={onRetry} />
      ) : null}
    </PageSection>
  )
}
