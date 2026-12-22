import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it } from 'vitest'
import { THEME_SCRIPT } from './theme'
import { ThemeToggle } from './theme-toggle'

describe('ThemeToggle', () => {
  beforeEach(() => {
    localStorage.clear()
    delete document.documentElement.dataset.theme
  })

  it('berganti dari gelap ke terang lalu kembali', async () => {
    render(<ThemeToggle />)
    await userEvent.click(screen.getByRole('button', { name: 'Ganti ke tema terang' }))
    expect(document.documentElement).toHaveAttribute('data-theme', 'light')
    await userEvent.click(screen.getByRole('button', { name: 'Ganti ke tema gelap' }))
    expect(document.documentElement).toHaveAttribute('data-theme', 'dark')
  })

  it('mengingat pilihan saat halaman dimuat ulang', async () => {
    render(<ThemeToggle />)
    await userEvent.click(screen.getByRole('button', { name: 'Ganti ke tema terang' }))
    delete document.documentElement.dataset.theme
    new Function(THEME_SCRIPT)()
    expect(document.documentElement).toHaveAttribute('data-theme', 'light')
  })
})
