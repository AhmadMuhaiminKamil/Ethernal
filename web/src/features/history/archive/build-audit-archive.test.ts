import { unzipSync, strFromU8 } from 'fflate'
import { describe, expect, it } from 'vitest'
import { createSampleAudits } from '../fixtures/sample-history'
import { buildAllAuditsArchive, buildAuditArchive } from './build-audit-archive'

const OPTIONS = { isSampleData: true }

describe('buildAuditArchive', () => {
  const [audit] = createSampleAudits()
  const files = unzipSync(buildAuditArchive(audit!, OPTIONS))

  it('memuat laporan Markdown, perubahan kode, dan ringkasan JSON', () => {
    expect(Object.keys(files).sort()).toEqual([
      'laporan-token-erc20-uji.md',
      'perbaikan/temuan-1-price-manipulation-by-amm.patch',
      'perbaikan/temuan-2-unauthorized-transfer.patch',
      'ringkasan.json',
    ])
  })

  it('hanya menyertakan perubahan kode untuk temuan yang berhasil diperbaiki', () => {
    expect(Object.keys(files).some((name) => name.includes('slippage'))).toBe(false)
  })

  it('mencatat nama proyek, waktu audit, dan jumlah temuan pada ringkasan', () => {
    const summary = JSON.parse(strFromU8(files['ringkasan.json'] ?? new Uint8Array())) as Record<
      string,
      unknown
    >
    expect(summary).toMatchObject({ projectName: 'token-erc20-uji', foundCount: 3, fixedCount: 2 })
    expect(typeof summary.auditedAt).toBe('string')
  })
})

describe('buildAllAuditsArchive', () => {
  it('menempatkan setiap audit di subfoldernya', () => {
    const audits = createSampleAudits()
    const files = unzipSync(buildAllAuditsArchive(audits, OPTIONS))
    const names = Object.keys(files)

    for (const audit of audits) {
      expect(names).toContain(`${audit.folder}/ringkasan.json`)
    }
    expect(names).toContain('riwayat/2026-12-02_1432_token-erc20-uji/laporan-token-erc20-uji.md')
  })
})
