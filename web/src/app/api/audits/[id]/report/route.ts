import { forwardToEngine } from '@/server/engine-proxy'

interface RouteContext {
  params: Promise<{ id: string }>
}

/** Mengunduh berkas laporan Markdown. */
export async function GET(_request: Request, { params }: RouteContext) {
  const { id } = await params
  return forwardToEngine(`/audits/${encodeURIComponent(id)}/report`)
}
