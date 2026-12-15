import type { ProjectFile, ProjectSummary } from '../types'

/** Folder yang tidak ikut diperiksa maupun dihitung. */
export const IGNORED_DIRECTORIES: readonly string[] = ['node_modules', '.git']

export type ProjectInspectionErrorCode = 'unreadable' | 'no-solidity'

export class ProjectInspectionError extends Error {
  readonly code: ProjectInspectionErrorCode

  constructor(code: ProjectInspectionErrorCode) {
    super(code)
    this.name = 'ProjectInspectionError'
    this.code = code
  }
}

function isInsideIgnoredDirectory(path: string): boolean {
  return path.split('/').some((segment) => IGNORED_DIRECTORIES.includes(segment))
}

/**
 * Memeriksa folder yang diunggah dan meringkasnya.
 * @throws {ProjectInspectionError} bila folder kosong atau tidak memuat berkas Solidity.
 */
export function inspectProject(files: readonly ProjectFile[]): ProjectSummary {
  const [firstFile] = files
  if (!firstFile) throw new ProjectInspectionError('unreadable')

  const solidityFileCount = files.filter(
    ({ path }) => path.endsWith('.sol') && !isInsideIgnoredDirectory(path),
  ).length
  if (solidityFileCount === 0) throw new ProjectInspectionError('no-solidity')

  const [rootFolder] = firstFile.path.split('/')
  return { name: rootFolder ?? firstFile.path, solidityFileCount }
}
