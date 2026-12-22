import { describe, expect, it } from 'vitest'
import { groupActivities } from './activity-groups'
import type { Activity, ActivityKind } from './types'

const make = (id: number, kind: ActivityKind, title: string): Activity => ({
  id,
  stage: 2,
  kind,
  title,
  detail: null,
})

describe('groupActivities', () => {
  it('memisahkan langkah menurut kelompoknya', () => {
    const groups = groupActivities([
      make(1, 'group', 'Category 1'),
      make(2, 'act', 'Read'),
      make(3, 'observe', 'Result'),
      make(4, 'group', 'Category 2'),
    ])
    expect(groups.map(({ title, steps }) => [title, steps.map(({ id }) => id)])).toEqual([
      ['Category 1', [2, 3]],
      ['Category 2', []],
    ])
  })

  it('menampung langkah tanpa kelompok', () => {
    expect(groupActivities([make(1, 'system', 'Build')])).toMatchObject([{ title: null }])
    expect(groupActivities([])).toEqual([])
  })
})
