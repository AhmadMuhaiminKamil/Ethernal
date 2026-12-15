import { content } from '@/content/id'
import { CATEGORY_COUNT } from '../../constants/categories'
import type { ProjectSummary } from '../../types'

interface InputSummaryProps {
  project: ProjectSummary
}

const { labels, verificationValue } = content.upload

/** Ringkasan masukan: proyek yang diunggah, jumlah kategori, jenis verifikasi, dan jumlah berkas. */
export function InputSummary({ project }: InputSummaryProps) {
  const rows: { label: string; value: string; isCode?: boolean }[] = [
    { label: labels.project, value: project.name, isCode: true },
    { label: labels.categories, value: String(CATEGORY_COUNT) },
    { label: labels.verification, value: verificationValue },
    { label: labels.solidityFiles, value: String(project.solidityFileCount) },
  ]

  return (
    <dl className="divide-line border-line divide-y border-t">
      {rows.map(({ label, value, isCode }) => (
        <div key={label} className="grid gap-1 py-3.5 text-sm sm:grid-cols-[336px_1fr]">
          <dt className="text-fg-secondary">{label}</dt>
          <dd className={isCode ? 'font-mono' : undefined}>{value}</dd>
        </div>
      ))}
    </dl>
  )
}
