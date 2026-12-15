import type { DownloadFile } from '@/features/audit/types'
import { responseError } from './response-error'

/** Mengunduh berkas dari alamat tertentu; nama berkas diambil dari header `Content-Disposition`. */
export async function fetchDownload(url: string, fallbackName: string): Promise<DownloadFile> {
  const response = await fetch(url)
  if (!response.ok) throw await responseError(response, 'Berkas tidak tersedia')
  const disposition = response.headers.get('content-disposition') ?? ''
  const filename = /filename="?([^";]+)"?/.exec(disposition)?.[1] ?? fallbackName
  return { filename, blob: await response.blob() }
}
