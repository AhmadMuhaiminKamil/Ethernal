import { forwardToEngine } from '@/server/engine-proxy'

/** Membuat audit baru: meneruskan arsip proyek (multipart) ke mesin Python. */
export async function POST(request: Request) {
  return forwardToEngine('/audits', { method: 'POST', body: await request.formData() })
}
