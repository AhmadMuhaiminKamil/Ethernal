'use client'

import { useMemo, useState } from 'react'
import { SiteFooter } from '@/components/layout/site-footer'
import { SiteHeader } from '@/components/layout/site-header'
import { useAuditSession } from '../hooks/use-audit-session'
import { useScrollOnPhaseChange } from '../hooks/use-scroll-on-phase-change'
import type { PreviewOptions } from '../preview/parse-preview-params'
import { createAuditService } from '../services/create-audit-service'
import type { AuditState } from '../state/audit-state'
import type { AuditSnapshot } from '../types'
import { HeroSection } from './hero-section'
import { ProgressSection } from './progress-section/progress-section'
import { ReportSection } from './report-section/report-section'
import { UploadSection } from './upload-section/upload-section'

interface AuditPageProps {
  preview: PreviewOptions
}

function getSnapshot(state: AuditState): AuditSnapshot | null {
  return 'snapshot' in state ? state.snapshot : null
}

/** Halaman tunggal Ethernal: bagian masukan, proses, dan laporan muncul berurutan. */
export function AuditPage({ preview }: AuditPageProps) {
  const service = useMemo(() => createAuditService(preview.mockOutcome), [preview.mockOutcome])
  const { state, selectProject, rejectProject, startAudit, reset, downloadFile } = useAuditSession({
    service,
    initialState: preview.initialState,
  })
  const [isInputOpen, setIsInputOpen] = useState(false)
  const [isProgressOpen, setIsProgressOpen] = useState(false)
  useScrollOnPhaseChange(state.phase, !preview.freeze)

  const snapshot = getSnapshot(state)

  return (
    <div data-frozen={preview.freeze ? 'true' : undefined}>
      <SiteHeader activePage="audit" />
      <main className="mx-auto w-full max-w-[1120px] px-6">
        <HeroSection />
        <UploadSection
          state={state}
          isExpanded={preview.expandAll || isInputOpen}
          onToggleExpanded={() => setIsInputOpen((open) => !open)}
          onFilesSelected={selectProject}
          onFilesUnreadable={rejectProject}
          onStartAudit={startAudit}
        />
        {snapshot ? (
          <ProgressSection
            snapshot={snapshot}
            isCollapsed={state.phase === 'completed'}
            isExpanded={preview.expandAll || isProgressOpen}
            onToggleExpanded={() => setIsProgressOpen((open) => !open)}
            onRetry={reset}
          />
        ) : null}
        {state.phase === 'completed' ? (
          <ReportSection
            report={state.report}
            showSampleBadge={preview.showSampleBadge && service.isSampleData}
            onDownload={downloadFile}
            onRestart={reset}
          />
        ) : null}
      </main>
      <SiteFooter />
    </div>
  )
}
