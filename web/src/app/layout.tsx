import type { Metadata } from 'next'
import type { ReactNode } from 'react'
import { content } from '@/content/id'
import { ThemeScript } from '@/features/theme/theme-script'
import './globals.css'

export const metadata: Metadata = {
  title: content.meta.title,
  description: content.meta.description,
}

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    // Atribut tema dipasang ThemeScript sebelum React berjalan.
    <html lang="id" suppressHydrationWarning>
      <head>
        <ThemeScript />
      </head>
      <body>{children}</body>
    </html>
  )
}
