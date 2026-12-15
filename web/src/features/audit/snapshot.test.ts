import { describe, expect, it } from 'vitest'
import { computeProgress, createSnapshot, createStageStates } from './snapshot'

describe('computeProgress', () => {
  it('bernilai 0 saat tahap pertama baru mulai', () => {
    const stages = createStageStates(['running', 'waiting', 'waiting', 'waiting', 'waiting'])
    expect(computeProgress(stages, 0)).toBe(0)
  })

  it('bernilai 30 saat tahap 1 selesai dan agen memeriksa kategori ke-4 dari 10', () => {
    const snapshot = createSnapshot({
      statuses: ['done', 'running', 'waiting', 'waiting', 'waiting'],
      runningFraction: 0.3,
    })
    expect(snapshot.progressPercent).toBe(30)
  })

  it('bernilai 100 saat kelima tahap selesai', () => {
    const stages = createStageStates(['done', 'done', 'done', 'done', 'done'])
    expect(computeProgress(stages, 0)).toBe(100)
  })

  it('tidak menghitung tahap yang gagal', () => {
    const stages = createStageStates(['failed', 'waiting', 'waiting', 'waiting', 'waiting'])
    expect(computeProgress(stages, 0.5)).toBe(0)
  })
})
