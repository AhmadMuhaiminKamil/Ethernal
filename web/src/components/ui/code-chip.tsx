'use client'

import { Check, Copy } from 'lucide-react'
import { useCopyToClipboard } from '@/hooks/use-copy-to-clipboard'

interface CodeChipProps {
  value: string
  copyLabel: string
  copiedLabel: string
}

/** Teks monospace pendek (mis. lokasi kode) dengan tombol salin. */
export function CodeChip({ value, copyLabel, copiedLabel }: CodeChipProps) {
  const { copied, copy } = useCopyToClipboard()

  return (
    <span className="rounded-control border-line bg-surface-2 inline-flex items-center gap-2 border px-2.5 py-1 font-mono text-xs">
      <span>{value}</span>
      <button
        type="button"
        onClick={() => void copy(value)}
        aria-label={copied ? copiedLabel : copyLabel}
        className="text-fg-muted hover:text-fg transition-colors"
      >
        {copied ? <Check className="text-success size-3.5" /> : <Copy className="size-3.5" />}
      </button>
    </span>
  )
}
