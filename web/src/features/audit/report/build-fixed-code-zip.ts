import { zipSync, strToU8 } from 'fflate'
import { slugify } from '@/lib/slugify'
import type { AuditReport } from '../types'

/** Berkas perubahan kode (diff) untuk setiap temuan yang berstatus diperbaiki. */
export function fixedPatchEntries(report: AuditReport): Record<string, Uint8Array> {
  const entries: Record<string, Uint8Array> = {}
  for (const finding of report.findings) {
    if (finding.fixStatus !== 'fixed') continue
    const name = `perbaikan/temuan-${finding.number}-${slugify(finding.category)}.patch`
    entries[name] = strToU8(finding.patch)
  }
  return entries
}

/**
 * Menyusun arsip perubahan kode untuk layanan lokal (data contoh).
 * Layanan mesin audit yang sebenarnya mengirim salinan proyek lengkap.
 */
export function buildFixedCodeZip(projectName: string, report: AuditReport): Uint8Array {
  return zipSync({
    'BACA-SAYA.md': strToU8(
      `# Kode yang sudah diperbaiki: ${projectName}\n\n` +
        'Folder `perbaikan/` berisi perubahan kode untuk setiap temuan yang berstatus diperbaiki.\n' +
        'Kode asli proyek tidak diubah.\n',
    ),
    ...fixedPatchEntries(report),
  })
}
