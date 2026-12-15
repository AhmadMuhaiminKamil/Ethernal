import { Play } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { content } from '@/content/id'
import type { AuditState } from '../../state/audit-state'
import type { ProjectFile } from '../../types'
import { InputSummary } from './input-summary'
import { UploadDropzone } from './upload-dropzone'

type FormState = Extract<AuditState, { phase: 'empty' | 'upload-error' | 'ready' }>

interface UploadFormProps {
  state: FormState
  onFilesSelected: (files: ProjectFile[]) => void
  onFilesUnreadable: () => void
  onStartAudit: () => void
}

const { upload } = content

function errorMessageOf(state: FormState): string | null {
  if (state.phase === 'upload-error') return state.message
  return state.phase === 'ready' ? state.error : null
}

/** Kartu unggah: area unggah, lalu ringkasan masukan dan tombol mulai setelah proyek terunggah. */
export function UploadForm({
  state,
  onFilesSelected,
  onFilesUnreadable,
  onStartAudit,
}: UploadFormProps) {
  return (
    <Card className="p-6">
      <UploadDropzone
        onFilesSelected={onFilesSelected}
        onFilesUnreadable={onFilesUnreadable}
        errorMessage={errorMessageOf(state)}
      />
      {state.phase === 'ready' ? (
        <div className="mt-6">
          <div className="mb-3 flex items-center justify-between">
            <h3 className="text-[15px] font-semibold">{upload.summaryTitle}</h3>
            <Badge tone="success">{upload.uploadedBadge}</Badge>
          </div>
          <InputSummary project={state.project} />
          <Button variant="primary" className="mt-6" onClick={onStartAudit}>
            <Play className="size-4" aria-hidden />
            {upload.startAudit}
          </Button>
        </div>
      ) : null}
    </Card>
  )
}
