import { siteConfig } from '@/config/site'
import { content } from '@/content/id'
import { UsageSteps } from './usage-steps'

export function HeroSection() {
  return (
    <section aria-labelledby="hero-heading" className="pt-14">
      <p className="text-fg-muted font-mono text-xs">{content.hero.eyebrow}</p>
      <h1 id="hero-heading" className="mt-3 text-[56px] leading-none font-bold tracking-tight">
        {siteConfig.name}
      </h1>
      <p className="text-fg-secondary mt-6 max-w-[760px] text-lg leading-relaxed">
        {content.hero.description}
      </p>
      <UsageSteps />
    </section>
  )
}
