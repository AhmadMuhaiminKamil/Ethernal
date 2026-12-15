import { describe, expect, it } from 'vitest'
import { EMPTY_REPORT, SAMPLE_REPORT } from '@/features/audit/fixtures/sample-report'
import { MockHistoryStore } from './mock-history-store'

function createFakeStorage(initial: Record<string, string> = {}) {
  const data = new Map(Object.entries(initial))
  return {
    getItem: (key: string) => data.get(key) ?? null,
    setItem: (key: string, value: string) => {
      data.set(key, value)
    },
    data,
  }
}

describe('MockHistoryStore', () => {
  it('mengisi empat audit contoh saat pertama kali dipakai', () => {
    const store = new MockHistoryStore(createFakeStorage())
    expect(store.list().map((audit) => audit.projectName)).toEqual([
      'token-erc20-uji',
      'vault-staking',
      'lending-pool',
      'governance-token',
    ])
  })

  it('menyimpan audit baru di paling atas dan di penyimpanan', () => {
    const storage = createFakeStorage()
    const store = new MockHistoryStore(storage)
    store.record({
      projectName: 'proyek-baru',
      auditedAt: new Date(2026, 11, 6, 8, 0),
      report: EMPTY_REPORT,
    })

    const [newest] = store.list()
    expect(newest?.projectName).toBe('proyek-baru')
    expect(newest?.folder).toBe('riwayat/2026-12-06_0800_proyek-baru')
    expect(storage.data.get('ethernal.history.v1')).toContain('proyek-baru')
  })

  it('memberi nama subfolder berbeda untuk audit yang kembar', () => {
    const store = new MockHistoryStore(createFakeStorage(), () => [])
    const input = {
      projectName: 'token',
      auditedAt: new Date(2026, 11, 6, 8, 0),
      report: SAMPLE_REPORT,
    }
    store.record(input)
    store.record(input)

    // Audit yang direkam belakangan dianggap lebih baru, sehingga tampil lebih dulu.
    expect(store.list().map((audit) => audit.folder)).toEqual([
      'riwayat/2026-12-06_0800_token-2',
      'riwayat/2026-12-06_0800_token',
    ])
  })

  it('menghapus audit berdasarkan id', () => {
    const store = new MockHistoryStore(createFakeStorage())
    const [first] = store.list()
    store.remove(first?.id ?? '')
    expect(store.list()).toHaveLength(3)
    expect(store.list().some((audit) => audit.id === first?.id)).toBe(false)
  })

  it('tidak mengisi ulang contoh setelah semua audit dihapus', () => {
    const store = new MockHistoryStore(createFakeStorage())
    store.list().forEach((audit) => store.remove(audit.id))
    expect(store.list()).toEqual([])
  })

  it('memakai memori bila penyimpanan menolak menulis', () => {
    const blocked = {
      getItem: () => null,
      setItem: () => {
        throw new Error('penuh')
      },
    }
    const store = new MockHistoryStore(blocked, () => [])
    store.record({ projectName: 'a', auditedAt: new Date(2026, 11, 6), report: EMPTY_REPORT })
    expect(store.list()).toHaveLength(1)
  })

  it('mengisi ulang contoh bila isi penyimpanan rusak', () => {
    const storage = createFakeStorage({ 'ethernal.history.v1': '{bukan json' })
    expect(new MockHistoryStore(storage).list()).toHaveLength(4)
  })

  it('bekerja di memori saja bila tidak ada penyimpanan', () => {
    const store = new MockHistoryStore(null, () => [])
    store.record({ projectName: 'a', auditedAt: new Date(2026, 11, 6), report: EMPTY_REPORT })
    expect(store.list()).toHaveLength(1)
  })
})
