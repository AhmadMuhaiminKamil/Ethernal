'use client'

import { Download } from 'lucide-react'
import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { content } from '@/content/id'
import { saveFile } from '@/lib/save-file'
import type { DownloadKind } from '../../hooks/use-audit-session'
import type { DownloadFile } from '../../types'

interface DownloadActionsProps {
  /** Tampilkan unduhan kode hanya bila ada perbaikan yang berhasil. */
  hasFixedCode: boolean
  onDownload: (kind: DownloadKind) => Promise<DownloadFile>
}

const { report } = content

/** Dua tombol unduh: berkas laporan Markdown dan salinan kode yang sudah diperbaiki. */
export function DownloadActions({ hasFixedCode, onDownload }: DownloadActionsProps) {
  const [pending, setPending] = useState<DownloadKind | null>(null)
  const [hasError, setHasError] = useState(false)

  const download = async (kind: DownloadKind) => {
    setPending(kind)
    setHasError(false)
    try {
      saveFile(await onDownload(kind))
    } catch {
      setHasError(true)
    } finally {
      setPending(null)
    }
  }

  return (
    <div className="flex flex-col items-end gap-2">
      <div className="flex flex-wrap gap-3">
        {hasFixedCode ? (
          <Button disabled={pending !== null} onClick={() => void download('fixed-code')}>
            <Download className="size-4" aria-hidden />
            {pending === 'fixed-code' ? report.preparingDownload : report.downloadFixedCode}
          </Button>
        ) : null}
        <Button
          variant="primary"
          disabled={pending !== null}
          onClick={() => void download('report')}
        >
          <Download className="size-4" aria-hidden />
          {pending === 'report' ? report.preparingDownload : report.downloadReport}
        </Button>
      </div>
      {hasError ? (
        <p role="alert" className="text-danger text-[13px]">
          {report.downloadFailed}
        </p>
      ) : null}
    </div>
  )
}
