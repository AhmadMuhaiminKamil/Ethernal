import { describe, expect, it } from 'vitest'
import { EMPTY_REPORT, SAMPLE_REPORT } from '../fixtures/sample-report'
import { buildReportMarkdown } from './build-report-markdown'

describe('buildReportMarkdown', () => {
  const markdown = buildReportMarkdown('token-erc20-uji', SAMPLE_REPORT, { isSampleData: true })

  it('memuat judul, jumlah temuan, dan jumlah yang sudah diperbaiki', () => {
    expect(markdown).toContain('# Laporan audit Ethernal: token-erc20-uji')
    expect(markdown).toContain('Kerentanan ditemukan: 3')
    expect(markdown).toContain('Sudah diperbaiki: 2')
  })

  it('memuat kategori, lokasi, alasan, dan status tiap temuan', () => {
    expect(markdown).toContain('Price Manipulation by AMM')
    expect(markdown).toContain('`Vault.sol:128`')
    expect(markdown).toContain('Perbaikan belum berhasil')
  })

  it('memuat kode PoC dan perubahan kode pada setiap temuan', () => {
    expect(markdown.match(/```solidity/g)).toHaveLength(3)
    expect(markdown.match(/```diff/g)).toHaveLength(3)
  })

  it('menandai data contoh hanya bila diminta', () => {
    expect(markdown).toContain('data contoh')
    const real = buildReportMarkdown('x', SAMPLE_REPORT, { isSampleData: false })
    expect(real).not.toContain('data contoh')
  })

  it('menyatakan tidak ada temuan pada laporan kosong', () => {
    const empty = buildReportMarkdown('x', EMPTY_REPORT, { isSampleData: false })
    expect(empty).toContain('Tidak ada kerentanan yang terbukti')
  })
})
