import { AuditPage, parsePreviewParams, type SearchParams } from '@/features/audit'

interface HomePageProps {
  searchParams: Promise<SearchParams>
}

export default async function HomePage({ searchParams }: HomePageProps) {
  const preview = parsePreviewParams(await searchParams)
  return <AuditPage preview={preview} />
}
