import type { DownloadFile } from '@/features/audit/types'

/** Jeda sebelum URL sementara dicabut, agar peramban sempat memulai unduhan. */
const REVOKE_DELAY_MS = 1000

/** Memicu unduhan berkas di peramban dari data yang sudah ada di memori. */
export function saveFile({ filename, blob }: DownloadFile): void {
  const url = URL.createObjectURL(blob)
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = filename
  document.body.append(anchor)
  anchor.click()
  anchor.remove()
  setTimeout(() => URL.revokeObjectURL(url), REVOKE_DELAY_MS)
}
