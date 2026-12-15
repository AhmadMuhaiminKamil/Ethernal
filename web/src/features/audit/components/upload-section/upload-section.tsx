import { PageSection } from '@/components/layout/page-section'
import { content } from '@/content/id'
import type { AuditState } from '../../state/audit-state'
import type { ProjectFile } from '../../types'
import { PhaseSummaryRow } from '../phase-summary-row'
import { InputInlineSummary } from './input-inline-summary'
import { InputSummary } from './input-summary'
import { UploadForm } from './upload-form'

interface UploadSectionProps {
  state: AuditState
  isExpanded: boolean
  onToggleExpanded: () => void
  onFilesSelected: (files: ProjectFile[]) => void
  onFilesUnreadable: () => void
  onStartAudit: () => void
}

/** Bagian masukan: formulir unggah, lalu diciutkan menjadi satu baris setelah audit dimulai. */
export function UploadSection({
  state,
  isExpanded,
  onToggleExpanded,
  onFilesSelected,
  onFilesUnreadable,
  onStartAudit,
}: UploadSectionProps) {
  if (state.phase === 'empty' || state.phase === 'upload-error' || state.phase === 'ready') {
    return (
      <PageSection id="unggah" title={content.upload.title}>
        <UploadForm
          state={state}
          onFilesSelected={onFilesSelected}
          onFilesUnreadable={onFilesUnreadable}
          onStartAudit={onStartAudit}
        />
      </PageSection>
    )
  }

  return (
    <div id="unggah" className="mt-14">
      <PhaseSummaryRow
        title={content.upload.collapsedTitle}
        summary={<InputInlineSummary project={state.project} />}
        isExpanded={isExpanded}
        onToggle={onToggleExpanded}
      >
        <InputSummary project={state.project} />
      </PhaseSummaryRow>
    </div>
  )
}
