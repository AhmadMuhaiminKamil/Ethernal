import pkg from '../../package.json'

export const siteConfig = {
  name: 'Ethernal',
  version: pkg.version,
  repositoryUrl:
    process.env.NEXT_PUBLIC_REPOSITORY_URL ?? 'https://github.com/AhmadMuhaiminKamil/Ethernal',
  modelLabel: 'DeepSeek V4.1 Flash',
} as const
