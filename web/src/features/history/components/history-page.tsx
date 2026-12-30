'use client'

import { useMemo } from 'react'
import { SiteFooter } from '@/components/layout/site-footer'
import { SiteHeader } from '@/components/layout/site-header'
import { content } from '@/content/id'
import { useHistory } from '../hooks/use-history'
import type { HistoryPreviewOptions } from '../preview/parse-history-preview'
import { createHistoryService } from '../services/create-history-service'
import { HistoryContent, HistoryError } from './history-content'

interface HistoryPageProps {
  preview: HistoryPreviewOptions
}

const { history } = content

/** Halaman riwayat: audit yang sudah selesai, dapat diunduh atau dihapus. */
export function HistoryPage({ preview }: HistoryPageProps) {
  const service = useMemo(() => createHistoryService(preview.source), [preview.source])
  const { loadState, busyId, hasActionError, reload, downloadEntry, downloadAll, remove } =
    useHistory(service)

  return (
    // Kaki halaman selalu di dasar layar, sehingga tidak melompat saat daftar selesai dimuat.
    <div className="flex min-h-svh flex-col" data-frozen={preview.freeze ? 'true' : undefined}>
      <SiteHeader activePage="history" />
      <main className="mx-auto w-full max-w-[1120px] flex-1 px-6">
        <section aria-labelledby="history-heading" className="pt-14 pb-10">
          <p className="text-fg-muted font-mono text-xs">{history.eyebrow}</p>
          <h1
            id="history-heading"
            className="mt-3 text-[44px] leading-none font-bold tracking-tight"
          >
            {history.title}
          </h1>
          <p className="text-fg-secondary mt-5 max-w-[640px] text-[15px] leading-relaxed">
            {history.description}
          </p>
        </section>
        {loadState.status === 'loading' ? (
          <p aria-live="polite" className="text-fg-secondary text-sm">
            {history.loading}
          </p>
        ) : null}
        {loadState.status === 'error' ? <HistoryError onRetry={reload} /> : null}
        {loadState.status === 'ready' ? (
          <HistoryContent
            listing={loadState.listing}
            showSampleBadge={preview.showSampleBadge && service.isSampleData}
            busyId={busyId}
            hasActionError={hasActionError}
            onDownload={(id) => void downloadEntry(id)}
            onDownloadAll={() => void downloadAll()}
            onRemove={(id) => void remove(id)}
          />
        ) : null}
      </main>
      <SiteFooter />
    </div>
  )
}
