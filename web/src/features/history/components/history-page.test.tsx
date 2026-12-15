import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { HistoryPage } from './history-page'

const saveFile = vi.hoisted(() => vi.fn())
vi.mock('@/lib/save-file', () => ({ saveFile }))

const SAMPLE = { source: 'sample', freeze: true, showSampleBadge: true } as const
const EMPTY = { source: 'empty', freeze: true, showSampleBadge: true } as const

describe('HistoryPage', () => {
  afterEach(() => {
    vi.restoreAllMocks()
    saveFile.mockClear()
  })

  it('menampilkan judul, jumlah audit, dan penanda data contoh', async () => {
    render(<HistoryPage preview={SAMPLE} />)
    expect(await screen.findByText('4 audit tersimpan')).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Riwayat audit' })).toBeInTheDocument()
    expect(screen.getByText(/Data contoh/)).toBeInTheDocument()
  })

  it('menampilkan kolom dan baris audit lengkap dengan lokasi subfolder', async () => {
    render(<HistoryPage preview={SAMPLE} />)
    await screen.findByText('4 audit tersimpan')

    for (const column of ['Proyek', 'Waktu audit', 'Ditemukan', 'Diperbaiki', 'Aksi']) {
      expect(screen.getByRole('columnheader', { name: column })).toBeInTheDocument()
    }
    const row = screen.getByRole('row', { name: /token-erc20-uji/ })
    expect(within(row).getByText('riwayat/2026-12-02_1432_token-erc20-uji')).toBeInTheDocument()
    expect(within(row).getByText('2 Des 2026, 14.32')).toBeInTheDocument()
  })

  it('menunjukkan direktori penyimpanan dan bahwa riwayat tidak dikirim ke server', async () => {
    render(<HistoryPage preview={SAMPLE} />)
    await screen.findByText('4 audit tersimpan')
    expect(screen.getByText('ethernal/riwayat/')).toBeInTheDocument()
    expect(screen.getByText(/Riwayat tidak dikirim ke server/)).toBeInTheDocument()
  })

  it('mengunduh seluruh audit lewat Unduh semua', async () => {
    const user = userEvent.setup()
    render(<HistoryPage preview={SAMPLE} />)
    await screen.findByText('4 audit tersimpan')

    await user.click(screen.getByRole('button', { name: 'Unduh semua' }))

    await waitFor(() => expect(saveFile).toHaveBeenCalledTimes(1))
    expect(saveFile.mock.calls[0]?.[0]).toMatchObject({ filename: 'riwayat-ethernal.zip' })
  })

  it('mengunduh satu audit lewat tombol Unduh pada barisnya', async () => {
    const user = userEvent.setup()
    render(<HistoryPage preview={SAMPLE} />)
    await screen.findByText('4 audit tersimpan')

    await user.click(screen.getByRole('button', { name: 'Unduh audit vault-staking' }))

    await waitFor(() => expect(saveFile).toHaveBeenCalledTimes(1))
    expect(saveFile.mock.calls[0]?.[0]).toMatchObject({
      filename: '2026-12-01_0915_vault-staking.zip',
    })
  })

  it('menghapus audit setelah dikonfirmasi', async () => {
    vi.spyOn(window, 'confirm').mockReturnValue(true)
    const user = userEvent.setup()
    render(<HistoryPage preview={SAMPLE} />)
    await screen.findByText('4 audit tersimpan')

    await user.click(screen.getByRole('button', { name: 'Hapus audit lending-pool' }))

    expect(await screen.findByText('3 audit tersimpan')).toBeInTheDocument()
    expect(screen.queryByText('lending-pool')).not.toBeInTheDocument()
  })

  it('tidak menghapus bila konfirmasi dibatalkan', async () => {
    vi.spyOn(window, 'confirm').mockReturnValue(false)
    const user = userEvent.setup()
    render(<HistoryPage preview={SAMPLE} />)
    await screen.findByText('4 audit tersimpan')

    await user.click(screen.getByRole('button', { name: 'Hapus audit lending-pool' }))

    expect(screen.getByText('4 audit tersimpan')).toBeInTheDocument()
  })

  it('menampilkan keadaan kosong dengan ajakan memulai audit', async () => {
    render(<HistoryPage preview={EMPTY} />)
    expect(await screen.findByText('Belum ada audit tersimpan')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Mulai audit' })).toHaveAttribute('href', '/')
    expect(screen.getByRole('button', { name: 'Unduh semua' })).toBeDisabled()
  })
})
