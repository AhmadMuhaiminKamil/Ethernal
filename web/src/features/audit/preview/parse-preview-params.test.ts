import { describe, expect, it } from 'vitest'
import { parsePreviewParams } from './parse-preview-params'

describe('parsePreviewParams', () => {
  it('berjalan normal tanpa parameter', () => {
    expect(parsePreviewParams({})).toEqual({
      initialState: null,
      freeze: false,
      expandAll: false,
      showSampleBadge: true,
      mockOutcome: 'completed',
    })
  })

  it('membaca keadaan awal dari ?state=', () => {
    expect(parsePreviewParams({ state: 'selesai' }).initialState?.phase).toBe('completed')
    expect(parsePreviewParams({ state: 'gagal-kompilasi' }).initialState?.phase).toBe(
      'compile-failed',
    )
    expect(parsePreviewParams({ state: 'berjalan' }).initialState?.phase).toBe('running')
  })

  it('mengabaikan nama keadaan yang tidak dikenal', () => {
    expect(parsePreviewParams({ state: 'ngawur' }).initialState).toBeNull()
  })

  it('membaca freeze, expand, dan demo', () => {
    const options = parsePreviewParams({ freeze: '1', expand: '1', demo: '0' })
    expect(options).toMatchObject({ freeze: true, expandAll: true, showSampleBadge: false })
  })

  it('memilih hasil mock dari ?mock=', () => {
    expect(parsePreviewParams({ mock: 'gagal-kompilasi' }).mockOutcome).toBe('compile-failed')
    expect(parsePreviewParams({ mock: 'selesai-nol' }).mockOutcome).toBe('completed-empty')
  })

  it('memakai nilai pertama bila parameter berulang', () => {
    expect(parsePreviewParams({ state: ['siap', 'selesai'] }).initialState?.phase).toBe('ready')
  })
})
