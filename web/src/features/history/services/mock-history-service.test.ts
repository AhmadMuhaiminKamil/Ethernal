import { describe, expect, it } from 'vitest'
import { MockHistoryService } from './mock-history-service'
import { MockHistoryStore } from './mock-history-store'

function createService() {
  return new MockHistoryService(new MockHistoryStore(null))
}

describe('MockHistoryService', () => {
  it('mengembalikan direktori penyimpanan dan audit terbaru lebih dulu', async () => {
    const listing = await createService().list()

    expect(listing.directory).toBe('ethernal/riwayat/')
    expect(listing.entries.map((entry) => entry.projectName)).toEqual([
      'token-erc20-uji',
      'vault-staking',
      'lending-pool',
      'governance-token',
    ])
  })

  it('menghitung jumlah ditemukan dan diperbaiki pada setiap baris', async () => {
    const { entries } = await createService().list()
    expect(entries.map((entry) => [entry.foundCount, entry.fixedCount])).toEqual([
      [3, 2],
      [1, 1],
      [2, 2],
      [0, 0],
    ])
  })

  it('menghapus satu audit dari daftar', async () => {
    const service = createService()
    const [first] = (await service.list()).entries
    await service.remove(first?.id ?? '')
    expect((await service.list()).entries).toHaveLength(3)
  })

  it('mengunduh satu audit sebagai berkas ZIP bernama subfoldernya', async () => {
    const service = createService()
    const [first] = (await service.list()).entries
    const file = await service.downloadEntry(first?.id ?? '')
    expect(file.filename).toBe('2026-12-02_1432_token-erc20-uji.zip')
    expect(file.blob.type).toBe('application/zip')
  })

  it('mengunduh seluruh audit sebagai satu berkas ZIP', async () => {
    const file = await createService().downloadAll()
    expect(file.filename).toBe('riwayat-ethernal.zip')
    expect(file.blob.size).toBeGreaterThan(0)
  })

  it('menolak mengunduh audit yang tidak ada', async () => {
    await expect(createService().downloadEntry('tidak-ada')).rejects.toThrow(
      'Audit tidak ditemukan',
    )
  })
})
