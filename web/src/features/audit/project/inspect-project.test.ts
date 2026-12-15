import { describe, expect, it } from 'vitest'
import type { ProjectFile } from '../types'
import { ProjectInspectionError, inspectProject } from './inspect-project'

function projectFiles(...paths: string[]): ProjectFile[] {
  return paths.map((path) => ({ path, file: new File([''], path.split('/').at(-1) ?? path) }))
}

describe('inspectProject', () => {
  it('menghitung berkas .sol dan mengambil nama folder induk', () => {
    const summary = inspectProject(
      projectFiles('token/src/Token.sol', 'token/src/Vault.sol', 'token/README.md'),
    )
    expect(summary).toEqual({ name: 'token', solidityFileCount: 2 })
  })

  it('mengabaikan berkas di dalam node_modules dan .git', () => {
    const summary = inspectProject(
      projectFiles('app/src/A.sol', 'app/node_modules/lib/B.sol', 'app/.git/C.sol'),
    )
    expect(summary.solidityFileCount).toBe(1)
  })

  it('menolak folder tanpa berkas Solidity', () => {
    expect(() => inspectProject(projectFiles('app/README.md'))).toThrow(ProjectInspectionError)
  })

  it('menolak folder kosong sebagai tidak terbaca', () => {
    expect(() => inspectProject([])).toThrow(expect.objectContaining({ code: 'unreadable' }))
  })
})
