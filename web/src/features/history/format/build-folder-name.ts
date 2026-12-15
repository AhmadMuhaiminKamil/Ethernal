import { slugify } from '@/lib/slugify'
import { HISTORY_FOLDER_PREFIX } from '../constants'

function pad(value: number): string {
  return String(value).padStart(2, '0')
}

/** Menyusun nama subfolder audit: `riwayat/<tahun>-<bulan>-<hari>_<jam><menit>_<proyek>`. */
export function buildFolderName(date: Date, projectName: string): string {
  const day = `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
  const time = `${pad(date.getHours())}${pad(date.getMinutes())}`
  return `${HISTORY_FOLDER_PREFIX}/${day}_${time}_${slugify(projectName)}`
}
