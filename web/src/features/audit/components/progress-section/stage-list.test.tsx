import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { PREVIEW_STATES } from '../../preview/preview-states'
import { StageList } from './stage-list'

function runningSnapshot() {
  const state = PREVIEW_STATES.berjalan
  if (state.phase !== 'running') throw new Error('Fixture berjalan tidak valid')
  return state.snapshot
}

describe('StageList', () => {
  it('menampilkan kelima tahap dengan nama dari laporan', () => {
    render(<StageList snapshot={runningSnapshot()} />)
    for (const name of [
      'Prapemrosesan proyek',
      'Pemeriksaan kode oleh agen',
      'Pembuktian dugaan dengan PoC',
      'Perbaikan kode',
      'Penyusunan laporan',
    ]) {
      expect(screen.getByText(name)).toBeInTheDocument()
    }
  })

  it('menandai status selesai, berjalan, dan menunggu dengan teks', () => {
    render(<StageList snapshot={runningSnapshot()} />)
    expect(screen.getAllByText('Selesai')).toHaveLength(1)
    expect(screen.getAllByText('Berjalan')).toHaveLength(1)
    expect(screen.getAllByText('Menunggu')).toHaveLength(3)
  })

  it('menampilkan nomor kategori pada tahap pemeriksaan agen', () => {
    render(<StageList snapshot={runningSnapshot()} />)
    expect(screen.getByText('Kategori 4 dari 10')).toBeInTheDocument()
  })

  it('mengumumkan tahap yang sedang berjalan untuk pembaca layar', () => {
    render(<StageList snapshot={runningSnapshot()} />)
    expect(
      screen.getByText('Pemeriksaan kode oleh agen: Berjalan', { selector: 'p' }),
    ).toBeInTheDocument()
  })
})
