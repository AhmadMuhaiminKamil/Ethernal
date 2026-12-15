/**
 * Membuat galat dari jawaban HTTP yang gagal. Mesin audit dan route proxy mengirim
 * `{ message }` (docs/api-contract.md); pesan itu dipakai apa adanya agar pengguna tahu
 * penyebabnya. Bila tidak ada, dipakai pesan cadangan beserta kode status.
 */
export async function responseError(response: Response, fallback: string): Promise<Error> {
  try {
    const body: unknown = await response.json()
    if (body && typeof body === 'object' && 'message' in body) {
      const { message } = body as { message: unknown }
      if (typeof message === 'string' && message.trim()) return new Error(message.trim())
    }
  } catch {
    // Badan jawaban bukan JSON (mis. halaman galat bawaan server).
  }
  return new Error(`${fallback} (${response.status})`)
}
