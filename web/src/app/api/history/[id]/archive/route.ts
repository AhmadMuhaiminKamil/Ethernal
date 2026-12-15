import { forwardToEngine } from '@/server/engine-proxy'

interface RouteContext {
  params: Promise<{ id: string }>
}

/** Laporan Markdown dan kode yang sudah diperbaiki dari satu audit, dalam satu berkas ZIP. */
export async function GET(_request: Request, { params }: RouteContext) {
  const { id } = await params
  return forwardToEngine(`/history/${encodeURIComponent(id)}/archive`)
}
