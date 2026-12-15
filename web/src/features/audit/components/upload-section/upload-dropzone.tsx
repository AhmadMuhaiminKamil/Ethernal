'use client'

import { Folder } from 'lucide-react'
import { useRef, useState, type ChangeEvent, type DragEvent } from 'react'
import { Button } from '@/components/ui/button'
import { content } from '@/content/id'
import { cn } from '@/lib/cn'
import { filesFromFileList } from '../../project/files-from-input'
import { readDroppedFolder } from '../../project/read-dropped-folder'
import type { ProjectFile } from '../../types'

interface UploadDropzoneProps {
  onFilesSelected: (files: ProjectFile[]) => void
  onFilesUnreadable: () => void
  errorMessage: string | null
}

const { upload } = content

/** Area unggah folder: tarik-dan-lepas atau pilih lewat tombol. */
export function UploadDropzone({
  onFilesSelected,
  onFilesUnreadable,
  errorMessage,
}: UploadDropzoneProps) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [isDragging, setIsDragging] = useState(false)

  const handleDrop = async (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    setIsDragging(false)
    try {
      onFilesSelected(await readDroppedFolder(event.dataTransfer))
    } catch {
      onFilesUnreadable()
    }
  }

  const handleInputChange = (event: ChangeEvent<HTMLInputElement>) => {
    const { files } = event.target
    if (files && files.length > 0) onFilesSelected(filesFromFileList(files))
    event.target.value = ''
  }

  return (
    <div>
      <div
        onDragOver={(event) => {
          event.preventDefault()
          setIsDragging(true)
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        className={cn(
          'rounded-card border-line-strong flex flex-wrap items-center gap-4 border border-dashed p-6 transition-colors',
          isDragging && 'border-accent bg-accent/5',
        )}
      >
        <span
          aria-hidden
          className="border-line bg-surface-2 text-fg-secondary flex size-12 shrink-0 items-center justify-center rounded-full border"
        >
          <Folder className="size-5" />
        </span>
        <div className="min-w-0 flex-1">
          <p className="text-[15px] font-semibold">{upload.dropzoneTitle}</p>
          <p className="text-fg-secondary mt-1 text-[13px]">{upload.dropzoneHint}</p>
        </div>
        <Button onClick={() => inputRef.current?.click()}>
          <Folder className="size-4" aria-hidden />
          {upload.chooseFolder}
        </Button>
        <input
          ref={inputRef}
          type="file"
          multiple
          tabIndex={-1}
          aria-hidden
          className="sr-only"
          onChange={handleInputChange}
          {...{ webkitdirectory: '' }}
        />
      </div>
      {errorMessage ? (
        <p role="alert" className="text-danger mt-3 text-sm">
          {errorMessage}
        </p>
      ) : null}
    </div>
  )
}
