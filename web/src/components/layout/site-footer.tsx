import { siteConfig } from '@/config/site'
import { content } from '@/content/id'

const { footer } = content

export function SiteFooter() {
  return (
    <footer className="border-line mt-24 border-t">
      <div className="text-fg-secondary mx-auto flex w-full max-w-[1120px] flex-col gap-2 px-6 py-8 text-[13px] sm:flex-row sm:items-center sm:justify-between">
        <p>
          {footer.reportIssuesPrefix}
          <a
            href={siteConfig.repositoryUrl}
            target="_blank"
            rel="noreferrer"
            className="hover:text-fg underline underline-offset-2 transition-colors"
          >
            {footer.reportIssuesLink}
          </a>
          {footer.reportIssuesSuffix}
        </p>
        <p>{footer.builtWith(siteConfig.modelLabel)}</p>
      </div>
    </footer>
  )
}
