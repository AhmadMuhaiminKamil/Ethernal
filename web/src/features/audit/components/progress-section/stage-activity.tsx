import { content } from '@/content/id'
import { groupActivities } from '../../activity-groups'
import type { Activity } from '../../types'
import { ActivityGroupPanel } from './activity-group-panel'
import { ActivityLog } from './activity-log'

interface StageActivityProps {
  stageName: string
  activities: Activity[]
  isRunning: boolean
  liveThought: string | null
}

/**
 * Kotak aktivitas milik satu tahap. Berbahasa Inggris agar seragam dengan penalaran asli LLM.
 * Kelompok terakhir dianggap sedang berjalan selama tahapnya berjalan.
 */
export function StageActivity({
  stageName,
  activities,
  isRunning,
  liveThought,
}: StageActivityProps) {
  const groups = groupActivities(activities)
  const live = isRunning ? liveThought : null

  return (
    <div lang="en" className="rounded-card border-line bg-canvas overflow-hidden border">
      <ul>
        {groups.map((group, index) => {
          const isLast = index === groups.length - 1
          const liveHere = isLast ? live : null
          return group.title === null ? (
            <li key={group.id}>
              <ActivityLog
                label={content.progress.activity.label(stageName)}
                steps={group.steps}
                liveThought={liveHere}
              />
            </li>
          ) : (
            <ActivityGroupPanel
              key={group.id}
              group={group}
              title={group.title}
              isRunning={isRunning && isLast}
              liveThought={liveHere}
            />
          )
        })}
      </ul>
    </div>
  )
}
