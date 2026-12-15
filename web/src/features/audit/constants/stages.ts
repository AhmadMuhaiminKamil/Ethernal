/**
 * Lima tahap alur kerja sistem (Gambar 3.2 pada laporan).
 * `weight` adalah porsi tahap terhadap kemajuan keseluruhan; jumlahnya 100.
 */
export const AUDIT_STAGES = [
  { id: 1, name: 'Prapemrosesan proyek', weight: 15 },
  { id: 2, name: 'Pemeriksaan kode oleh agen', weight: 50 },
  { id: 3, name: 'Pembuktian dugaan dengan PoC', weight: 15 },
  { id: 4, name: 'Perbaikan kode', weight: 15 },
  { id: 5, name: 'Penyusunan laporan', weight: 5 },
] as const

export type StageId = (typeof AUDIT_STAGES)[number]['id']

export const STAGE_COUNT = AUDIT_STAGES.length
