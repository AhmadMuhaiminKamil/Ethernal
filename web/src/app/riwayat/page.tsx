import type { Metadata } from 'next'
import { content } from '@/content/id'
import { HistoryPage, parseHistoryPreview } from '@/features/history'
import type { SearchParams } from '@/lib/search-params'

export const metadata: Metadata = {
  title: content.history.metaTitle,
}

interface HistoryRoutePageProps {
  searchParams: Promise<SearchParams>
}

export default async function HistoryRoutePage({ searchParams }: HistoryRoutePageProps) {
  const preview = parseHistoryPreview(await searchParams)
  return <HistoryPage preview={preview} />
}
