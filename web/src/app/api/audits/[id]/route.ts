import { forwardToEngine } from '@/server/engine-proxy'

interface RouteContext {
  params: Promise<{ id: string }>
}

/** Mengambil potret keadaan audit (tahap, kemajuan, hasil). */
export async function GET(_request: Request, { params }: RouteContext) {
  const { id } = await params
  return forwardToEngine(`/audits/${encodeURIComponent(id)}`)
}
