# Kontrak API: website dan mesin Python

Website memanggil route Next.js `/api/audits`, yang meneruskan permintaan ke mesin Python pada
`ENGINE_URL` (lihat `web/src/server/engine-proxy.ts`). Mesin harus menyediakan endpoint berikut
dengan jalur yang sama, tanpa awalan `/api`.

| Metode | Jalur mesin | Fungsi |
|---|---|---|
| `POST` | `/audits` | Membuat audit dari arsip proyek |
| `GET` | `/audits/{id}` | Potret keadaan audit |
| `GET` | `/audits/{id}/report` | Berkas laporan Markdown |
| `GET` | `/audits/{id}/fixed-code` | Arsip salinan kode yang sudah diperbaiki |

## `POST /audits`

`multipart/form-data` dengan dua bidang:

- `projectName`: nama folder proyek.
- `project`: arsip zip berisi folder proyek (tanpa `node_modules` dan `.git`).

Jawaban `201`: `{ "id": "string" }`.

## `GET /audits/{id}`

Jawaban `200` berupa `AuditSnapshot`:

```ts
interface AuditSnapshot {
  stages: { id: 1 | 2 | 3 | 4 | 5; status: 'waiting' | 'running' | 'done' | 'failed' }[]
  progressPercent: number // 0 sampai 100
  categoryProgress: { current: number; total: number } | null // hanya saat tahap 2 berjalan
  outcome: 'running' | 'completed' | 'compile-failed'
  compileError: string | null // pesan kesalahan, hanya bila outcome = compile-failed
  report: AuditReport | null // hanya bila outcome = completed
}

interface AuditReport {
  findings: Finding[]
}

interface Finding {
  number: number
  category: string // salah satu dari sepuluh kategori
  location: { file: string; line: number }
  reason: string // alasan dalam bahasa yang mudah dipahami
  fixStatus: 'fixed' | 'fix-failed'
  pocCode: string // kode PoC
  patch: string // perubahan kode (diff)
}
```

Tahap berurutan: 1 Prapemrosesan proyek, 2 Pemeriksaan kode oleh agen, 3 Pembuktian dugaan dengan
PoC, 4 Perbaikan kode, 5 Penyusunan laporan. Website memantau endpoint ini setiap 1,5 detik sampai
`outcome` bukan `running`.

### Aturan yang harus dipenuhi mesin

- `report.findings` hanya memuat dugaan yang **terbukti** oleh PoC. Dugaan yang tidak terbukti atau
  tidak dapat diverifikasi tidak masuk.
- `fixStatus = 'fixed'` hanya bila PoC yang sama gagal pada kode yang sudah diperbaiki. Perbaikan
  yang tidak lolos setelah tiga percobaan berstatus `fix-failed`.
- Bila kompilasi gagal: tahap 1 berstatus `failed`, tahap lain `waiting`, `outcome =
  'compile-failed'`, `compileError` terisi, dan `report = null`.
- Kode asli proyek tidak diubah. Perbaikan ditulis pada salinan.

## `GET /audits/{id}/report`

`text/markdown` dengan header `Content-Disposition: attachment; filename="laporan-<proyek>.md"`.
Berkas memuat seluruh isi laporan beserta kode PoC dan perubahan kode pada setiap temuan.

## `GET /audits/{id}/fixed-code`

`application/zip` dengan header `Content-Disposition: attachment; filename="kode-diperbaiki-<proyek>.zip"`.
Berisi salinan proyek dengan perbaikan yang berhasil.

## Riwayat

Mesin Python menyimpan setiap audit yang **selesai** secara otomatis di folder `riwayat/` di dalam
folder Ethernal pada komputer pengguna (bukan di server). Audit yang berhenti karena kompilasi
gagal tidak disimpan. Setiap audit berada di satu subfolder bernama
`riwayat/<tahun>-<bulan>-<hari>_<jam><menit>_<proyek>` (mis. `riwayat/2026-12-02_1432_token-erc20-uji`)
yang memuat laporan Markdown, salinan kode yang sudah diperbaiki, dan berkas ringkasan JSON.

| Metode | Jalur mesin | Fungsi |
|---|---|---|
| `GET` | `/history` | Daftar audit tersimpan, terbaru lebih dulu |
| `GET` | `/history/archive` | Seluruh audit dalam satu ZIP (tombol Unduh semua) |
| `GET` | `/history/{id}/archive` | Laporan Markdown dan kode yang sudah diperbaiki dari satu audit, dalam satu ZIP |
| `DELETE` | `/history/{id}` | Menghapus satu audit dari folder riwayat |

Jalur website adalah `/api/history...` dengan bentuk yang sama.

### `GET /history`

```ts
interface HistoryListing {
  directory: string // direktori penyimpanan, mis. "ethernal/riwayat/"
  entries: HistoryEntry[] // terbaru lebih dulu
}

interface HistoryEntry {
  id: string
  projectName: string
  folder: string // subfolder audit, mis. "riwayat/2026-12-02_1432_token-erc20-uji"
  auditedAt: string // waktu audit, ISO 8601
  foundCount: number // jumlah kerentanan yang ditemukan
  fixedCount: number // jumlah yang sudah diperbaiki
}
```

Berkas ringkasan JSON di setiap subfolder memuat `projectName`, `auditedAt`, `foundCount`, dan
`fixedCount`. Unduhan ZIP memakai `Content-Disposition: attachment`; nama berkasnya mengikuti nama
subfolder (satu audit) atau `riwayat-ethernal.zip` (semua).

## Galat

Mesin menjawab kode HTTP yang sesuai dengan isi JSON `{ "message": "..." }`. Bila `ENGINE_URL`
belum diatur, route Next.js menjawab `503`; bila mesin tidak terjangkau, `502`.
