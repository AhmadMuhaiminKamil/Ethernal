import { createSampleAudits } from '../fixtures/sample-history'
import type { HistoryService } from './history-service'
import { HttpHistoryService } from './http-history-service'
import { MockHistoryService } from './mock-history-service'
import { MockHistoryStore, getMockHistoryStore } from './mock-history-store'

/** Asal data pada layanan mock: penyimpanan peramban, empat audit contoh tetap, atau kosong. */
export type HistorySource = 'storage' | 'sample' | 'empty'

/** Memilih layanan dari `NEXT_PUBLIC_AUDIT_SERVICE`: `http` untuk mesin Python, selain itu mock. */
export function createHistoryService(source: HistorySource): HistoryService {
  if (process.env.NEXT_PUBLIC_AUDIT_SERVICE === 'http') return new HttpHistoryService()
  if (source === 'sample')
    return new MockHistoryService(new MockHistoryStore(null, createSampleAudits))
  if (source === 'empty') return new MockHistoryService(new MockHistoryStore(null, () => []))
  return new MockHistoryService(getMockHistoryStore())
}
