import type { ProjectFile } from '../types'
import { IGNORED_DIRECTORIES } from './inspect-project'

/** Mengubah daftar berkas dari `<input webkitdirectory>` menjadi berkas proyek. */
export function filesFromFileList(fileList: FileList): ProjectFile[] {
  return Array.from(fileList)
    .map((file) => ({ path: file.webkitRelativePath || file.name, file }))
    .filter(({ path }) => !path.split('/').some((part) => IGNORED_DIRECTORIES.includes(part)))
}
