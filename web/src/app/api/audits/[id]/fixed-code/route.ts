import { forwardToEngine } from '@/server/engine-proxy'

interface RouteContext {
  params: Promise<{ id: string }>
}

/** Mengunduh salinan proyek yang sudah diperbaiki (arsip zip). */
export async function GET(_request: Request, { params }: RouteContext) {
  const { id } = await params
  return forwardToEngine(`/audits/${encodeURIComponent(id)}/fixed-code`)
}
