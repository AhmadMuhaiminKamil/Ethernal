import { AlignLeft, ArrowUpRight } from 'lucide-react'
import Link from 'next/link'
import { Badge } from '@/components/ui/badge'
import { siteConfig } from '@/config/site'
import { content } from '@/content/id'
import { ThemeToggle } from '@/features/theme/theme-toggle'
import { cn } from '@/lib/cn'

export type ActivePage = 'audit' | 'history'

interface SiteHeaderProps {
  activePage: ActivePage
}

const NAV_LINK_CLASSES =
  'relative flex h-16 items-center px-3 text-sm transition-colors hover:text-fg'
const ACTIVE_MARK_CLASSES =
  "after:absolute after:inset-x-3 after:bottom-0 after:h-0.5 after:bg-accent after:content-['']"

const NAV_ITEMS = [
  { page: 'audit', href: '/', label: content.header.nav.audit },
  { page: 'history', href: '/riwayat', label: content.header.nav.history },
] as const

export function SiteHeader({ activePage }: SiteHeaderProps) {
  return (
    <header className="border-line border-b">
      <div className="mx-auto flex min-h-16 w-full max-w-[1120px] flex-wrap items-center justify-between gap-x-6 px-6">
        <Link href="/" className="flex items-center gap-3">
          <span
            aria-hidden
            className="bg-accent text-canvas flex size-5 items-center justify-center rounded-[5px]"
          >
            <AlignLeft className="size-3.5" strokeWidth={3} />
          </span>
          <span className="text-[15px] font-semibold">{siteConfig.name}</span>
          <Badge className="font-mono" aria-label={`Versi ${siteConfig.version}`}>
            v{siteConfig.version}
          </Badge>
        </Link>
        <nav aria-label={content.header.navLabel} className="flex items-center">
          {NAV_ITEMS.map(({ page, href, label }) => {
            const isActive = page === activePage
            return (
              <Link
                key={page}
                href={href}
                aria-current={isActive ? 'page' : undefined}
                className={cn(
                  NAV_LINK_CLASSES,
                  isActive ? `text-fg ${ACTIVE_MARK_CLASSES}` : 'text-fg-secondary',
                )}
              >
                {label}
              </Link>
            )
          })}
          <a
            href={siteConfig.repositoryUrl}
            target="_blank"
            rel="noreferrer"
            className={cn(NAV_LINK_CLASSES, 'text-fg-secondary gap-1')}
          >
            {content.header.repository}
            <ArrowUpRight className="size-3.5" aria-hidden />
          </a>
          <ThemeToggle />
        </nav>
      </div>
    </header>
  )
}
