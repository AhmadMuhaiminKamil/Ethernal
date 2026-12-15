import { afterEach, describe, expect, it, vi } from 'vitest'
import { forwardToEngine } from './engine-proxy'

vi.mock('server-only', () => ({}))

describe('forwardToEngine', () => {
  afterEach(() => {
    vi.unstubAllEnvs()
    vi.unstubAllGlobals()
  })

  it('menjawab 503 bila ENGINE_URL belum diatur', async () => {
    vi.stubEnv('ENGINE_URL', '')
    const response = await forwardToEngine('/audits/1')
    expect(response.status).toBe(503)
  })

  it('meneruskan isi dan header unduhan dari mesin', async () => {
    vi.stubEnv('ENGINE_URL', 'http://engine.test')
    const fetchMock = vi.fn().mockResolvedValue(
      new Response('# laporan', {
        status: 200,
        headers: {
          'content-type': 'text/markdown',
          'content-disposition': 'attachment; filename="laporan.md"',
          'x-rahasia': 'jangan diteruskan',
        },
      }),
    )
    vi.stubGlobal('fetch', fetchMock)

    const response = await forwardToEngine('/audits/1/report')

    expect(String(fetchMock.mock.calls[0]?.[0])).toBe('http://engine.test/audits/1/report')
    expect(await response.text()).toBe('# laporan')
    expect(response.headers.get('content-disposition')).toContain('laporan.md')
    expect(response.headers.get('x-rahasia')).toBeNull()
  })

  it('menjawab 502 bila mesin tidak dapat dihubungi', async () => {
    vi.stubEnv('ENGINE_URL', 'http://engine.test')
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new Error('refused')))
    const response = await forwardToEngine('/audits/1')
    expect(response.status).toBe(502)
  })
})
