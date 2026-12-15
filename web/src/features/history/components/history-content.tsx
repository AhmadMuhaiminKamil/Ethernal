import { Button } from '@/components/ui/button'
import { content } from '@/content/id'
import { ALL_ENTRIES } from '../hooks/use-history'
import type { HistoryListing } from '../types'
import { EmptyHistory } from './empty-history'
import { HistoryTable } from './history-table'
import { HistoryToolbar } from './history-toolbar'
import { StorageDirectory } from './storage-directory'

interface HistoryContentProps {
  listing: HistoryListing
  showSampleBadge: boolean
  busyId: string | null
  hasActionError: boolean
  onDownload: (id: string) => void
  onDownloadAll: () => void
  onRemove: (id: string) => void
}

const { history } = content

/** Isi halaman riwayat setelah daftar berhasil dimuat. */
export function HistoryContent({
  listing,
  showSampleBadge,
  busyId,
  hasActionError,
  onDownload,
  onDownloadAll,
  onRemove,
}: HistoryContentProps) {
  const isBusy = busyId !== null
  const hasEntries = listing.entries.length > 0

  return (
    <>
      <HistoryToolbar
        total={listing.entries.length}
        showSampleBadge={showSampleBadge}
        isDisabled={isBusy}
        onDownloadAll={onDownloadAll}
      />
      {hasEntries ? (
        <HistoryTable
          entries={listing.entries}
          isDisabled={isBusy}
          onDownload={onDownload}
          onRemove={onRemove}
        />
      ) : (
        <EmptyHistory />
      )}
      {busyId === ALL_ENTRIES ? (
        <p aria-live="polite" className="text-fg-secondary mt-3 text-[13px]">
          {content.report.preparingDownload}
        </p>
      ) : null}
      {hasActionError ? (
        <p role="alert" className="text-danger mt-3 text-[13px]">
          {history.actionFailed}
        </p>
      ) : null}
      <StorageDirectory directory={listing.directory} />
      <p className="text-fg-secondary mt-4 text-xs">{history.archiveNote}</p>
    </>
  )
}

interface HistoryErrorProps {
  onRetry: () => void
}

/** Pesan saat daftar riwayat tidak dapat dimuat. */
export function HistoryError({ onRetry }: HistoryErrorProps) {
  return (
    <div role="alert" className="flex flex-wrap items-center gap-3 text-sm">
      <p className="text-danger">{history.loadFailed}</p>
      <Button size="sm" onClick={onRetry}>
        {history.retry}
      </Button>
    </div>
  )
}
