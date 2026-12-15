import { getMockHistoryStore } from '@/features/history/services/mock-history-store'
import type { AuditService } from './audit-service'
import { HttpAuditService } from './http-audit-service'
import { MockAuditService } from './mock-audit-service'
import type { MockOutcome } from './mock-audit-timeline'

/** Memilih layanan dari `NEXT_PUBLIC_AUDIT_SERVICE`: `http` untuk mesin Python, selain itu mock. */
export function createAuditService(mockOutcome: MockOutcome): AuditService {
  if (process.env.NEXT_PUBLIC_AUDIT_SERVICE === 'http') return new HttpAuditService()
  return new MockAuditService({ outcome: mockOutcome, historyRecorder: getMockHistoryStore() })
}
