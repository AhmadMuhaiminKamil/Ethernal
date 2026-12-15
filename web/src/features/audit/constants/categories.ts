/** Sepuluh kategori kerentanan logika bisnis yang diperiksa (Tabel 3.1 pada laporan). */
export const VULNERABILITY_CATEGORIES = [
  'Approval Not Cleared',
  'Risky First Deposit',
  'Price Manipulation by AMM',
  'Price Manipulation by Buying Tokens',
  'Vote Manipulation by Flashloan',
  'Front Running',
  'Wrong Interest Rate Order',
  'Wrong Checkpoint Order',
  'Slippage',
  'Unauthorized Transfer',
] as const

export type VulnerabilityCategory = (typeof VULNERABILITY_CATEGORIES)[number]

export const CATEGORY_COUNT = VULNERABILITY_CATEGORIES.length
