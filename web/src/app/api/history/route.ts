import { forwardToEngine } from '@/server/engine-proxy'

/** Daftar audit yang tersimpan pada folder riwayat. */
export async function GET() {
  return forwardToEngine('/history')
}
