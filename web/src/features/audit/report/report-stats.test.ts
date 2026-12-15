import { describe, expect, it } from 'vitest'
import { EMPTY_REPORT, SAMPLE_REPORT } from '../fixtures/sample-report'
import { countFixed, countFound } from './report-stats'

describe('report stats', () => {
  it('menghitung semua temuan sebagai ditemukan', () => {
    expect(countFound(SAMPLE_REPORT)).toBe(3)
  })

  it('hanya menghitung temuan berstatus diperbaiki sebagai sudah diperbaiki', () => {
    expect(countFixed(SAMPLE_REPORT)).toBe(2)
  })

  it('bernilai nol pada laporan tanpa temuan', () => {
    expect(countFound(EMPTY_REPORT)).toBe(0)
    expect(countFixed(EMPTY_REPORT)).toBe(0)
  })
})
