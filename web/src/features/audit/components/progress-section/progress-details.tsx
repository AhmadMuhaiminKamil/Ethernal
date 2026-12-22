import type { AuditSnapshot } from '../../types'
import { OverallProgress } from './overall-progress'
import { StageList } from './stage-list'

interface ProgressDetailsProps {
  snapshot: AuditSnapshot
}

/** Kemajuan keseluruhan dan daftar lima tahap beserta aktivitasnya. */
export function ProgressDetails({ snapshot }: ProgressDetailsProps) {
  return (
    <>
      <OverallProgress percent={snapshot.progressPercent} />
      <StageList snapshot={snapshot} />
    </>
  )
}
