import { describe, expect, it } from 'vitest'
import { buildFolderName } from './build-folder-name'
import { formatAuditTime } from './format-audit-time'

describe('formatAuditTime', () => {
  it('menulis tanggal dengan nama bulan singkat dan jam dengan titik', () => {
    const iso = new Date(2026, 11, 2, 14, 32).toISOString()
    expect(formatAuditTime(iso)).toBe('2 Des 2026, 14.32')
  })

  it('melengkapi jam dan menit dengan nol di depan', () => {
    const iso = new Date(2026, 10, 25, 9, 5).toISOString()
    expect(formatAuditTime(iso)).toBe('25 Nov 2026, 09.05')
  })
})

describe('buildFolderName', () => {
  it('menyusun nama subfolder dari tanggal, jam, dan nama proyek', () => {
    const name = buildFolderName(new Date(2026, 11, 2, 14, 32), 'Token ERC20 Uji')
    expect(name).toBe('riwayat/2026-12-02_1432_token-erc20-uji')
  })
})
