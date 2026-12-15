import { render, screen, within } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { EMPTY_REPORT, SAMPLE_REPORT } from '../../fixtures/sample-report'
import { ReportSection } from './report-section'

const noop = vi.fn()

function renderReport(report = SAMPLE_REPORT, showSampleBadge = true) {
  render(
    <ReportSection
      report={report}
      showSampleBadge={showSampleBadge}
      onDownload={vi.fn()}
      onRestart={noop}
    />,
  )
}

describe('ReportSection', () => {
  it('menampilkan jumlah ditemukan dan sudah diperbaiki', () => {
    renderReport()
    const found = screen.getByText('Kerentanan ditemukan').parentElement
    const fixed = screen.getByText('Sudah diperbaiki').parentElement
    expect(found).toHaveTextContent('3')
    expect(fixed).toHaveTextContent('2')
    expect(fixed).toHaveTextContent('dari 3 temuan')
  })

  it('menampilkan nomor, kategori, lokasi, alasan, dan status tiap temuan', () => {
    renderReport()
    const items = screen.getAllByRole('listitem')
    expect(items).toHaveLength(3)
    const first = within(items[0] as HTMLElement)
    expect(first.getByText('#1')).toBeInTheDocument()
    expect(first.getByText('Price Manipulation by AMM')).toBeInTheDocument()
    expect(first.getByText('Vault.sol:128')).toBeInTheDocument()
    expect(first.getByText(/Harga aset dihitung langsung/)).toBeInTheDocument()
    expect(first.getByText('Diperbaiki')).toBeInTheDocument()
    expect(screen.getByText('Perbaikan belum berhasil')).toBeInTheDocument()
  })

  it('menyediakan dua unduhan dan tombol audit proyek lain', () => {
    renderReport()
    expect(screen.getByRole('button', { name: 'Unduh laporan' })).toBeInTheDocument()
    expect(
      screen.getByRole('button', { name: 'Unduh kode yang sudah diperbaiki' }),
    ).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Audit proyek lain' })).toBeInTheDocument()
  })

  it('memberi tahu bahwa audit tersimpan otomatis dengan tautan ke riwayat', () => {
    renderReport()
    expect(screen.getByText(/tersimpan otomatis di/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Riwayat' })).toHaveAttribute('href', '/riwayat')
  })

  it('menyembunyikan penanda data contoh bila diminta', () => {
    renderReport(SAMPLE_REPORT, false)
    expect(screen.queryByText(/Data contoh/)).not.toBeInTheDocument()
  })

  it('menampilkan keadaan kosong tanpa unduhan kode bila tidak ada temuan', () => {
    renderReport(EMPTY_REPORT)
    expect(screen.getByText(/Tidak ada kerentanan yang terbukti/)).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Unduh kode yang sudah diperbaiki' })).toBeNull()
  })
})
