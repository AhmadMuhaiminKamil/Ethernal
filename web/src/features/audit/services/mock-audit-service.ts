import type { AuditSnapshot, ProjectSource } from '../types'
import type { AuditListener, AuditRun, AuditService, HistoryRecorder } from './audit-service'
import { createLocalDownloads } from './local-downloads'
import { buildMockTimeline, type MockOutcome } from './mock-audit-timeline'

interface MockAuditServiceOptions {
  outcome?: MockOutcome
  /** Pengali kecepatan jeda; 0 membuat semua potret dikirim segera (untuk uji). */
  timeScale?: number
  /** Bila ada, audit yang selesai disimpan otomatis ke riwayat. */
  historyRecorder?: HistoryRecorder
}

/** Layanan audit tiruan: memutar urutan potret contoh tanpa memanggil mesin Python. */
export class MockAuditService implements AuditService {
  readonly isSampleData = true

  private readonly outcome: MockOutcome
  private readonly timeScale: number
  private readonly historyRecorder: HistoryRecorder | undefined

  constructor({
    outcome = 'completed',
    timeScale = 1,
    historyRecorder,
  }: MockAuditServiceOptions = {}) {
    this.outcome = outcome
    this.timeScale = timeScale
    this.historyRecorder = historyRecorder
  }

  startAudit(source: ProjectSource, listener: AuditListener): AuditRun {
    const timeline = buildMockTimeline(this.outcome)
    const finalReport = timeline.at(-1)?.snapshot.report ?? { findings: [] }
    const timers: ReturnType<typeof setTimeout>[] = []

    let elapsedMs = 0
    for (const step of timeline) {
      elapsedMs += step.delayMs * this.timeScale
      timers.push(setTimeout(() => this.deliver(step.snapshot, source, listener), elapsedMs))
    }

    return {
      cancel: () => timers.forEach(clearTimeout),
      ...createLocalDownloads(source.summary.name, finalReport, this.isSampleData),
    }
  }

  private deliver(snapshot: AuditSnapshot, source: ProjectSource, listener: AuditListener): void {
    listener.onSnapshot(snapshot)
    if (snapshot.outcome === 'completed' && snapshot.report) {
      this.historyRecorder?.record({
        projectName: source.summary.name,
        auditedAt: new Date(),
        report: snapshot.report,
      })
    }
  }
}
