import { forwardToEngine } from '@/server/engine-proxy'

interface RouteContext {
  params: Promise<{ id: string }>
}

/** Menghapus satu audit dari folder riwayat. */
export async function DELETE(_request: Request, { params }: RouteContext) {
  const { id } = await params
  return forwardToEngine(`/history/${encodeURIComponent(id)}`, { method: 'DELETE' })
}
