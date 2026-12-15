import 'server-only'

const PASSTHROUGH_HEADERS = ['content-type', 'content-disposition']

function engineUnavailable(): Response {
  return Response.json(
    { message: 'Mesin audit belum dikonfigurasi. Atur ENGINE_URL pada .env.local.' },
    { status: 503 },
  )
}

/**
 * Meneruskan permintaan ke mesin audit Python dan mengembalikan jawabannya apa adanya,
 * termasuk berkas unduhan (laporan Markdown dan arsip kode).
 */
export async function forwardToEngine(path: string, init?: RequestInit): Promise<Response> {
  const engineUrl = process.env.ENGINE_URL
  if (!engineUrl) return engineUnavailable()

  let upstream: Response
  try {
    upstream = await fetch(new URL(path, engineUrl), { ...init, cache: 'no-store' })
  } catch {
    return Response.json({ message: 'Mesin audit tidak dapat dihubungi.' }, { status: 502 })
  }

  const headers = new Headers()
  for (const name of PASSTHROUGH_HEADERS) {
    const value = upstream.headers.get(name)
    if (value) headers.set(name, value)
  }
  return new Response(upstream.body, { status: upstream.status, headers })
}
