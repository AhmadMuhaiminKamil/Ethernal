'use client'

import { useLayoutEffect, useRef } from 'react'
import type { ActivityStep } from '../../activity-groups'
import { ActivityItem } from './activity-item'
import { LiveThought } from './live-thought'

interface ActivityLogProps {
  label: string
  steps: ActivityStep[]
  /** Teks yang sedang ditulis LLM; `null` bila kelompok ini tidak sedang menunggu LLM. */
  liveThought: string | null
}

/** Jarak dari dasar (piksel) yang masih dianggap "sedang mengikuti" langkah terbaru. */
const FOLLOW_THRESHOLD_PX = 48

/** Daftar langkah yang dapat digulir, terbaru di bawah. */
export function ActivityLog({ label, steps, liveThought }: ActivityLogProps) {
  const listRef = useRef<HTMLDivElement>(null)
  const isFollowing = useRef(true)

  // Daftar mengikuti langkah terbaru, kecuali pengguna sedang menggulir ke atas untuk membaca.
  useLayoutEffect(() => {
    const list = listRef.current
    if (list && isFollowing.current) list.scrollTop = list.scrollHeight
  }, [steps.length, liveThought])

  const handleScroll = () => {
    const list = listRef.current
    if (!list) return
    isFollowing.current =
      list.scrollHeight - list.scrollTop - list.clientHeight < FOLLOW_THRESHOLD_PX
  }

  if (steps.length === 0 && liveThought === null) return null

  return (
    <div
      ref={listRef}
      onScroll={handleScroll}
      tabIndex={0}
      role="region"
      aria-label={label}
      className="max-h-[360px] overflow-y-auto p-1"
    >
      <ol>
        {steps.map((step) => (
          <ActivityItem key={step.id} step={step} />
        ))}
      </ol>
      {liveThought !== null ? <LiveThought text={liveThought} /> : null}
    </div>
  )
}
