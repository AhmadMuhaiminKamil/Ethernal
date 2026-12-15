import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { SAMPLE_PROJECT } from '../fixtures/sample-project'
import type { AuditSnapshot, ProjectSource } from '../types'
import { MockAuditService } from './mock-audit-service'

const SOURCE: ProjectSource = { summary: SAMPLE_PROJECT, files: [] }

describe('MockAuditService', () => {
  beforeEach(() => vi.useFakeTimers())
  afterEach(() => vi.useRealTimers())

  it('mengirim potret berurutan sampai selesai', () => {
    const snapshots: AuditSnapshot[] = []
    new MockAuditService().startAudit(SOURCE, {
      onSnapshot: (snapshot) => snapshots.push(snapshot),
      onError: () => {},
    })

    vi.runAllTimers()

    expect(snapshots.length).toBeGreaterThan(5)
    expect(snapshots.at(-1)?.outcome).toBe('completed')
  })

  it('berhenti mengirim potret setelah dibatalkan', () => {
    const onSnapshot = vi.fn()
    const run = new MockAuditService().startAudit(SOURCE, { onSnapshot, onError: () => {} })

    vi.advanceTimersByTime(100)
    run.cancel()
    const countAtCancel = onSnapshot.mock.calls.length
    vi.runAllTimers()

    expect(onSnapshot).toHaveBeenCalledTimes(countAtCancel)
  })

  it('menyimpan audit yang selesai ke riwayat', () => {
    const record = vi.fn()
    new MockAuditService({ historyRecorder: { record } }).startAudit(SOURCE, {
      onSnapshot: () => {},
      onError: () => {},
    })

    vi.runAllTimers()

    expect(record).toHaveBeenCalledTimes(1)
    expect(record.mock.calls[0]?.[0]).toMatchObject({ projectName: 'token-erc20-uji' })
    expect(record.mock.calls[0]?.[0].report.findings).toHaveLength(3)
  })

  it('tidak menyimpan ke riwayat bila proyek gagal dikompilasi', () => {
    const record = vi.fn()
    new MockAuditService({ outcome: 'compile-failed', historyRecorder: { record } }).startAudit(
      SOURCE,
      { onSnapshot: () => {}, onError: () => {} },
    )

    vi.runAllTimers()

    expect(record).not.toHaveBeenCalled()
  })

  it('menyediakan berkas laporan Markdown dan arsip kode', async () => {
    const run = new MockAuditService().startAudit(SOURCE, {
      onSnapshot: () => {},
      onError: () => {},
    })

    const report = await run.reportFile()
    const fixedCode = await run.fixedCodeFile()

    expect(report.filename).toBe('laporan-token-erc20-uji.md')
    expect(fixedCode.filename).toBe('kode-diperbaiki-token-erc20-uji.zip')
    expect(await report.blob.text()).toContain('Kerentanan ditemukan: 3')
  })
})
