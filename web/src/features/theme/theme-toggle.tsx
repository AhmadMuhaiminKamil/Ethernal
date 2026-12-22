'use client'

import { Moon, Sun } from 'lucide-react'
import { useSyncExternalStore } from 'react'
import { content } from '@/content/id'
import { applyTheme, DEFAULT_THEME, readTheme, subscribeTheme } from './theme'

/** Tombol ganti tema. Ikon dan namanya menunjukkan tema yang akan dipakai setelah ditekan. */
export function ThemeToggle() {
  const theme = useSyncExternalStore(subscribeTheme, readTheme, () => DEFAULT_THEME)
  const next = theme === 'dark' ? 'light' : 'dark'
  const Icon = next === 'light' ? Sun : Moon
  const label = content.header.switchTheme[next]

  return (
    <button
      type="button"
      onClick={() => applyTheme(next)}
      aria-label={label}
      title={label}
      className="rounded-control border-line-strong bg-surface-2 text-fg-secondary hover:text-fg hover:bg-line ml-2 flex size-9 items-center justify-center border transition-colors"
    >
      <Icon className="size-4" aria-hidden />
    </button>
  )
}
