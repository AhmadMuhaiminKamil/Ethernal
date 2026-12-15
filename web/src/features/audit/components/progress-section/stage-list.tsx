import { content } from '@/content/id'
import { AUDIT_STAGES } from '../../constants/stages'
import type { AuditSnapshot } from '../../types'
import { StageItem } from './stage-item'

interface StageListProps {
  snapshot: AuditSnapshot
}

const AGENT_STAGE_ID = 2

/** Tahap yang perlu diumumkan ke pembaca layar: yang berjalan, atau yang gagal. */
function findAnnouncedStage(snapshot: AuditSnapshot) {
  return snapshot.stages.find(({ status }) => status === 'running' || status === 'failed')
}

export function StageList({ snapshot }: StageListProps) {
  const { categoryProgress, stages } = snapshot
  const announced = findAnnouncedStage(snapshot)
  const announcedName = AUDIT_STAGES.find(({ id }) => id === announced?.id)?.name

  return (
    <>
      <ol className="mt-6">
        {AUDIT_STAGES.map(({ id, name }, index) => {
          const status = stages.find((stage) => stage.id === id)?.status ?? 'waiting'
          const detail =
            id === AGENT_STAGE_ID && status === 'running' && categoryProgress
              ? content.progress.categoryProgress(categoryProgress.current, categoryProgress.total)
              : undefined

          return (
            <StageItem
              key={id}
              id={id}
              name={name}
              status={status}
              detail={detail}
              isLast={index === AUDIT_STAGES.length - 1}
            />
          )
        })}
      </ol>
      <p className="sr-only" aria-live="polite">
        {announced && announcedName
          ? content.progress.announcement(announcedName, content.progress.status[announced.status])
          : ''}
      </p>
    </>
  )
}
