import { Fragment } from 'react'
import { content } from '@/content/id'
import { CATEGORY_COUNT } from '../../constants/categories'
import type { ProjectSummary } from '../../types'

interface InputInlineSummaryProps {
  project: ProjectSummary
}

const { categoriesSuffix, solidityFilesSuffix, verificationValue } = content.upload

/** Ringkasan masukan dalam satu baris, dipakai saat bagian masukan diciutkan. */
export function InputInlineSummary({ project }: InputInlineSummaryProps) {
  const details = [
    `${CATEGORY_COUNT} ${categoriesSuffix}`,
    verificationValue,
    `${project.solidityFileCount} ${solidityFilesSuffix}`,
  ]

  return (
    <>
      <span className="text-fg font-mono text-[13px]">{project.name}</span>
      {details.map((detail, index) => (
        <Fragment key={detail}>
          {index > 0 ? (
            <span aria-hidden className="hidden sm:inline">
              ·
            </span>
          ) : null}
          <span>{detail}</span>
        </Fragment>
      ))}
    </>
  )
}
