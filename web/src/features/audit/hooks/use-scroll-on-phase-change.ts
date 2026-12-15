'use client'

import { useEffect, useRef } from 'react'
import type { AuditPhase } from '../state/audit-state'

const TARGET_BY_PHASE: Partial<Record<AuditPhase, string>> = {
  running: 'proses',
  'compile-failed': 'proses',
  completed: 'laporan',
}

/** Menggulir ke bagian yang baru muncul saat fase berubah. Tidak aktif pada tampilan pertama. */
export function useScrollOnPhaseChange(phase: AuditPhase, enabled: boolean) {
  const previousPhase = useRef(phase)

  useEffect(() => {
    if (previousPhase.current === phase) return
    previousPhase.current = phase

    const targetId = TARGET_BY_PHASE[phase]
    if (!enabled || !targetId) return

    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    document
      .getElementById(targetId)
      ?.scrollIntoView({ behavior: prefersReducedMotion ? 'auto' : 'smooth', block: 'start' })
  }, [phase, enabled])
}
