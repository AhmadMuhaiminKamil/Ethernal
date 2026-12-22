'use client'

import { THEME_SCRIPT } from './theme'

/** Skrip tema. Di peramban tipenya teks biasa karena skrip hanya perlu berjalan satu kali. */
export function ThemeScript() {
  return (
    <script
      type={typeof window === 'undefined' ? 'text/javascript' : 'text/plain'}
      suppressHydrationWarning
      dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }}
    />
  )
}
