import { forwardToEngine } from '@/server/engine-proxy'

/** Seluruh audit dalam satu berkas ZIP (tombol Unduh semua). */
export async function GET() {
  return forwardToEngine('/history/archive')
}
