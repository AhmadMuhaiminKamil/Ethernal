export type Theme = 'dark' | 'light'

export const DEFAULT_THEME: Theme = 'dark'
const STORAGE_KEY = 'ethernal-theme'
const CHANGE_EVENT = 'ethernal-theme-change'

/**
 * Dijalankan sebelum halaman digambar agar tema pilihan pengguna langsung dipakai dan halaman
 * tidak berkedip dari gelap ke terang.
 */
export const THEME_SCRIPT = `try{if(localStorage.getItem(${JSON.stringify(STORAGE_KEY)})==="light")document.documentElement.dataset.theme="light"}catch{}`

export function readTheme(): Theme {
  return document.documentElement.dataset.theme === 'light' ? 'light' : DEFAULT_THEME
}

export function applyTheme(theme: Theme): void {
  const root = document.documentElement
  // Transisi warna dimatikan sesaat agar seluruh halaman berganti tema bersamaan.
  root.dataset.themeSwitching = ''
  root.dataset.theme = theme
  void getComputedStyle(root).color
  delete root.dataset.themeSwitching
  try {
    localStorage.setItem(STORAGE_KEY, theme)
  } catch {
    // Penyimpanan peramban dapat diblokir; tema tetap berlaku sampai halaman dimuat ulang.
  }
  window.dispatchEvent(new Event(CHANGE_EVENT))
}

export function subscribeTheme(onChange: () => void): () => void {
  window.addEventListener(CHANGE_EVENT, onChange)
  return () => window.removeEventListener(CHANGE_EVENT, onChange)
}
