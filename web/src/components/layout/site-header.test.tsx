import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { SiteHeader } from './site-header'

describe('SiteHeader', () => {
  it('menampilkan tautan Audit, Riwayat, dan Repositori', () => {
    render(<SiteHeader activePage="audit" />)
    const nav = screen.getByRole('navigation', { name: 'Navigasi utama' })

    expect(nav).toContainElement(screen.getByRole('link', { name: 'Audit' }))
    expect(screen.getByRole('link', { name: 'Riwayat' })).toHaveAttribute('href', '/riwayat')
    expect(screen.getByRole('link', { name: /Repositori/ })).toHaveAttribute('target', '_blank')
  })

  it('menandai halaman yang sedang dibuka', () => {
    render(<SiteHeader activePage="history" />)
    expect(screen.getByRole('link', { name: 'Riwayat' })).toHaveAttribute('aria-current', 'page')
    expect(screen.getByRole('link', { name: 'Audit' })).not.toHaveAttribute('aria-current')
  })

  it('menampilkan nomor versi', () => {
    render(<SiteHeader activePage="audit" />)
    expect(screen.getByText('v1.0.0')).toBeInTheDocument()
  })
})
