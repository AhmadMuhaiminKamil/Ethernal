import type { ReactNode } from 'react'
import { cn } from '@/lib/cn'

interface PageSectionProps {
  id: string
  title: string
  /** Elemen tambahan di samping judul, mis. penanda atau tombol. */
  titleAddon?: ReactNode
  description?: string
  actions?: ReactNode
  className?: string
  children: ReactNode
}

/** Bagian halaman bertajuk: judul di kiri, aksi di kanan, isi di bawahnya. */
export function PageSection({
  id,
  title,
  titleAddon,
  description,
  actions,
  className,
  children,
}: PageSectionProps) {
  const headingId = `${id}-heading`

  return (
    <section id={id} aria-labelledby={headingId} className={cn('mt-14', className)}>
      <div className="mb-5 flex flex-wrap items-end justify-between gap-4">
        <div>
          <div className="flex flex-wrap items-center gap-3">
            <h2 id={headingId} className="text-2xl font-semibold tracking-tight">
              {title}
            </h2>
            {titleAddon}
          </div>
          {description ? <p className="text-fg-secondary mt-1 text-sm">{description}</p> : null}
        </div>
        {actions}
      </div>
      {children}
    </section>
  )
}
