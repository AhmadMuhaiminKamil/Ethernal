import { describe, expect, it } from 'vitest'
import { SAMPLE_PROJECT } from '../fixtures/sample-project'
import { SAMPLE_REPORT } from '../fixtures/sample-report'
import { createSnapshot } from '../snapshot'
import { auditReducer } from './audit-reducer'
import { INITIAL_AUDIT_STATE, type AuditState } from './audit-state'

const READY: AuditState = { phase: 'ready', project: SAMPLE_PROJECT, error: null }
const RUNNING = auditReducer(READY, { type: 'audit-started' })

const COMPLETED_SNAPSHOT = createSnapshot({
  statuses: ['done', 'done', 'done', 'done', 'done'],
  outcome: 'completed',
  report: SAMPLE_REPORT,
})

describe('auditReducer', () => {
  it('memilih proyek dari keadaan kosong membuat keadaan siap', () => {
    const next = auditReducer(INITIAL_AUDIT_STATE, {
      type: 'project-selected',
      project: SAMPLE_PROJECT,
    })
    expect(next).toEqual(READY)
  })

  it('menolak proyek menampilkan galat unggah', () => {
    const next = auditReducer(INITIAL_AUDIT_STATE, { type: 'project-rejected', message: 'gagal' })
    expect(next).toEqual({ phase: 'upload-error', message: 'gagal' })
  })

  it('memulai audit hanya dari keadaan siap', () => {
    expect(RUNNING.phase).toBe('running')
    expect(auditReducer(INITIAL_AUDIT_STATE, { type: 'audit-started' })).toBe(INITIAL_AUDIT_STATE)
  })

  it('tidak membiarkan proyek baru menimpa audit yang sedang berjalan', () => {
    const next = auditReducer(RUNNING, { type: 'project-selected', project: SAMPLE_PROJECT })
    expect(next).toBe(RUNNING)
  })

  it('potret berhasil membuat keadaan selesai membawa laporan', () => {
    const next = auditReducer(RUNNING, { type: 'snapshot-received', snapshot: COMPLETED_SNAPSHOT })
    expect(next).toMatchObject({ phase: 'completed', report: SAMPLE_REPORT })
  })

  it('potret gagal kompilasi menghentikan proses tanpa laporan', () => {
    const snapshot = createSnapshot({
      statuses: ['failed', 'waiting', 'waiting', 'waiting', 'waiting'],
      outcome: 'compile-failed',
      compileError: 'galat',
    })
    const next = auditReducer(RUNNING, { type: 'snapshot-received', snapshot })
    expect(next.phase).toBe('compile-failed')
  })

  it('mengabaikan potret yang datang saat tidak sedang berjalan', () => {
    const next = auditReducer(READY, { type: 'snapshot-received', snapshot: COMPLETED_SNAPSHOT })
    expect(next).toBe(READY)
  })

  it('galat layanan mengembalikan ke keadaan siap dengan pesan', () => {
    const next = auditReducer(RUNNING, { type: 'audit-failed', message: 'tidak terhubung' })
    expect(next).toEqual({ phase: 'ready', project: SAMPLE_PROJECT, error: 'tidak terhubung' })
  })

  it('reset kembali ke keadaan kosong dari fase mana pun', () => {
    const completed = auditReducer(RUNNING, {
      type: 'snapshot-received',
      snapshot: COMPLETED_SNAPSHOT,
    })
    expect(auditReducer(completed, { type: 'reset' })).toEqual(INITIAL_AUDIT_STATE)
  })
})
