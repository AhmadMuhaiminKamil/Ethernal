import type { Metadata } from 'next'
import type { ReactNode } from 'react'
import { content } from '@/content/id'
import './globals.css'

export const metadata: Metadata = {
  title: content.meta.title,
  description: content.meta.description,
}

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="id">
      <body>{children}</body>
    </html>
  )
}
