import { describe, expect, it } from 'vitest'
import { CATEGORY_COUNT } from '../constants/categories'
import { buildMockTimeline } from './mock-audit-timeline'

describe('buildMockTimeline', () => {
  const completed = buildMockTimeline('completed')

  it('dimulai segera dengan tahap pertama berjalan', () => {
    expect(completed[0]?.delayMs).toBe(0)
    expect(completed[0]?.snapshot.stages[0]?.status).toBe('running')
  })

  it('kemajuan tidak pernah turun dan berakhir di 100', () => {
    const percents = completed.map((step) => step.snapshot.progressPercent)
    expect(percents).toEqual([...percents].sort((a, b) => a - b))
    expect(percents.at(-1)).toBe(100)
  })

  it('memeriksa kesepuluh kategori satu per satu', () => {
    const categorySteps = completed.filter((step) => step.snapshot.categoryProgress)
    expect(categorySteps).toHaveLength(CATEGORY_COUNT)
    expect(categorySteps.at(-1)?.snapshot.categoryProgress).toEqual({
      current: CATEGORY_COUNT,
      total: CATEGORY_COUNT,
    })
  })

  it('berakhir selesai dengan laporan berisi temuan', () => {
    const last = completed.at(-1)?.snapshot
    expect(last?.outcome).toBe('completed')
    expect(last?.report?.findings.length).toBeGreaterThan(0)
  })

  it('varian tanpa temuan berakhir dengan laporan kosong', () => {
    const last = buildMockTimeline('completed-empty').at(-1)?.snapshot
    expect(last?.report?.findings).toEqual([])
  })

  it('varian gagal kompilasi berhenti di tahap pertama tanpa laporan', () => {
    const timeline = buildMockTimeline('compile-failed')
    const last = timeline.at(-1)?.snapshot
    expect(timeline).toHaveLength(2)
    expect(last?.outcome).toBe('compile-failed')
    expect(last?.stages[0]?.status).toBe('failed')
    expect(last?.compileError).toBeTruthy()
    expect(last?.report).toBeNull()
  })
})
