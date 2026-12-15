import { describe, expect, it } from 'vitest'
import { responseError } from './response-error'

describe('responseError', () => {
  it('memakai pesan dari mesin audit', async () => {
    const response = Response.json(
      { message: 'DEEPSEEK_API_KEY belum diatur pada engine/.env.' },
      { status: 503 },
    )
    const error = await responseError(response, 'Unggahan ditolak')
    expect(error.message).toBe('DEEPSEEK_API_KEY belum diatur pada engine/.env.')
  })

  it('kembali ke pesan cadangan bila badan jawaban bukan JSON', async () => {
    const response = new Response('<html>Internal Server Error</html>', { status: 500 })
    const error = await responseError(response, 'Status audit tidak tersedia')
    expect(error.message).toBe('Status audit tidak tersedia (500)')
  })

  it('kembali ke pesan cadangan bila message kosong atau bukan teks', async () => {
    const empty = await responseError(Response.json({ message: '  ' }, { status: 400 }), 'Gagal')
    const wrong = await responseError(Response.json({ message: 42 }, { status: 400 }), 'Gagal')
    expect(empty.message).toBe('Gagal (400)')
    expect(wrong.message).toBe('Gagal (400)')
  })
})
