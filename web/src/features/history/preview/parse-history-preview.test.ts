import { describe, expect, it } from 'vitest'
import { parseHistoryPreview } from './parse-history-preview'

describe('parseHistoryPreview', () => {
  it('memakai penyimpanan peramban tanpa parameter', () => {
    expect(parseHistoryPreview({})).toEqual({
      source: 'storage',
      freeze: false,
      showSampleBadge: true,
    })
  })

  it('memilih data contoh tetap atau riwayat kosong lewat ?state=', () => {
    expect(parseHistoryPreview({ state: 'contoh' }).source).toBe('sample')
    expect(parseHistoryPreview({ state: 'kosong' }).source).toBe('empty')
    expect(parseHistoryPreview({ state: 'ngawur' }).source).toBe('storage')
  })

  it('membaca freeze dan demo', () => {
    expect(parseHistoryPreview({ freeze: '1', demo: '0' })).toMatchObject({
      freeze: true,
      showSampleBadge: false,
    })
  })
})
