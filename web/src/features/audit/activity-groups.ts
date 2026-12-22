import type { Activity, StepKind } from './types'

export type ActivityStep = Activity & { kind: StepKind }

/** Langkah-langkah untuk satu kategori, dugaan, atau temuan. */
export interface ActivityGroup {
  id: number
  /** `null` untuk langkah yang tidak berkelompok, mis. kompilasi awal. */
  title: string | null
  detail: string | null
  steps: ActivityStep[]
}

/** Membagi aktivitas satu tahap menjadi kelompok; setiap `group` membuka kelompok baru. */
export function groupActivities(activities: readonly Activity[]): ActivityGroup[] {
  const groups: ActivityGroup[] = []
  for (const activity of activities) {
    const { id, kind, title, detail } = activity
    if (kind === 'group') {
      groups.push({ id, title, detail, steps: [] })
      continue
    }
    if (groups.length === 0) groups.push({ id, title: null, detail: null, steps: [] })
    groups.at(-1)?.steps.push({ ...activity, kind })
  }
  return groups
}
