'use client'

import { useCallback, useEffect, useRef, useState } from 'react'

const RESET_DELAY_MS = 1500

/** Menyalin teks ke papan klip dan menandai `copied` sebentar sebagai umpan balik. */
export function useCopyToClipboard() {
  const [copied, setCopied] = useState(false)
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null)

  useEffect(
    () => () => {
      if (timerRef.current) clearTimeout(timerRef.current)
    },
    [],
  )

  const copy = useCallback(async (text: string) => {
    await navigator.clipboard.writeText(text)
    setCopied(true)
    if (timerRef.current) clearTimeout(timerRef.current)
    timerRef.current = setTimeout(() => setCopied(false), RESET_DELAY_MS)
  }, [])

  return { copied, copy }
}
