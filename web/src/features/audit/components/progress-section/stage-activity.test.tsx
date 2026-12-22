import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it } from 'vitest'
import { createSnapshot } from '../../snapshot'
import type { Activity, StageStatus } from '../../types'
import { StageList } from './stage-list'

const ACTIVITIES: Activity[] = [
  { id: 1, stage: 1, kind: 'system', title: 'Build successful', detail: null },
  { id: 2, stage: 2, kind: 'group', title: 'Category 1 of 10: Approval Not Cleared', detail: null },
  { id: 3, stage: 2, kind: 'observe', title: 'No suspicions', detail: null },
  { id: 4, stage: 2, kind: 'group', title: 'Category 2 of 10: Risky First Deposit', detail: null },
  { id: 5, stage: 2, kind: 'act', title: 'Find candidate functions', detail: null },
  { id: 6, stage: 5, kind: 'system', title: 'Report completed', detail: null },
]

function renderStages(statuses: StageStatus[], liveThought: string | null = null) {
  const snapshot = createSnapshot({ statuses, activities: ACTIVITIES, liveThought })
  return render(<StageList snapshot={snapshot} />)
}

const RUNNING: StageStatus[] = ['done', 'running', 'waiting', 'waiting', 'waiting']

describe('Aktivitas per tahap', () => {
  it('membuka tahap dan kategori yang sedang berjalan saja', () => {
    renderStages(RUNNING, 'checking totalSupply')
    expect(screen.getByRole('button', { name: /Category 2 of 10/ })).toHaveAttribute(
      'aria-expanded',
      'true',
    )
    expect(screen.getByText('Find candidate functions')).toBeVisible()
    expect(screen.getByText('checking totalSupply')).toBeVisible()
    expect(screen.getByRole('button', { name: /Category 1 of 10/ })).toHaveAttribute(
      'aria-expanded',
      'false',
    )
    expect(screen.queryByText('Build successful')).not.toBeInTheDocument()
  })

  it('menulis hasil setiap kategori yang sudah selesai', () => {
    renderStages(RUNNING)
    expect(screen.getByRole('button', { name: /Category 1 of 10.*No suspicions/ })).toBeVisible()
  })

  it('tahap yang sudah selesai dapat dibuka kembali', async () => {
    renderStages(RUNNING)
    await userEvent.click(screen.getByRole('button', { name: /Prapemrosesan proyek/ }))
    expect(screen.getByText('Build successful')).toBeVisible()
  })

  it('penyusunan laporan tidak memiliki kotak aktivitas', () => {
    renderStages(['done', 'done', 'done', 'done', 'done'])
    expect(screen.queryByRole('button', { name: /Penyusunan laporan/ })).not.toBeInTheDocument()
  })
})
