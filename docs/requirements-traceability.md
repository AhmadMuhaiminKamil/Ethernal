# Keterlacakan: laporan skripsi ke website

Setiap hal yang disebut laporan tentang website dipetakan ke kode yang mewujudkannya. Acuannya
adalah `Skripsi_revisi.docx` (2 Desember 2026), yang memuat halaman audit dan halaman riwayat.
Jalur file relatif terhadap `web/src/`.

| No | Isi laporan | Subbab | Diwujudkan di | Verifikasi |
|---|---|---|---|---|
| 1 | Website bernama Ethernal terdiri atas dua halaman (audit dan riwayat) yang dibuka lewat peramban; seluruh proses audit berlangsung pada halaman audit | 3.3 | `app/page.tsx`, `app/riwayat/page.tsx`, `features/audit/components/audit-page.tsx` | Rute `/` dan `/riwayat` |
| 2 | Bagian atas halaman memuat nama alat | 3.3.2 | `hero-section.tsx`, `components/layout/site-header.tsx` | Manual |
| 3 | Nomor versi | 3.3.2 | `site-header.tsx`, `config/site.ts` (dari `package.json`) | Manual |
| 4 | Tautan Audit dan Riwayat, serta tautan repositori, pada bagian atas halaman (juga tampil pada halaman riwayat) | 3.3.2 | `components/layout/site-header.tsx`, `site-footer.tsx` | `site-header.test.tsx` |
| 5 | Deskripsi singkat | 3.3.2 | `hero-section.tsx`, `content/id.ts` | Manual |
| 6 | Petunjuk penggunaan dalam tiga langkah | 3.3.2 | `usage-steps.tsx` | Manual |
| 7 | Satu masukan: folder proyek, diunggah dengan tarik-lepas atau tombol Pilih folder | 3.2.1, 3.3.2 | `upload-section/upload-dropzone.tsx`, `project/read-dropped-folder.ts`, `project/files-from-input.ts` | Manual |
| 8 | Folder berisi kode Solidity | 3.2.2 | `project/inspect-project.ts` | `inspect-project.test.ts` |
| 9 | Ringkasan masukan: proyek yang diunggah, jumlah kategori, jenis verifikasi, jumlah berkas Solidity | 3.3.2 | `upload-section/input-summary.tsx` | Manual |
| 10 | Audit dimulai dengan tombol Mulai audit | 3.3.2 | `upload-section/upload-form.tsx` | Manual |
| 11 | Bagian proses muncul pada halaman yang sama | 3.3.1 | `audit-page.tsx`, `hooks/use-scroll-on-phase-change.ts` | Manual |
| 12 | Lima tahap bernama persis seperti Gambar 3.2 | 3.2.1, 3.3.1 | `constants/stages.ts`, `progress-section/stage-list.tsx` | `stage-list.test.tsx` |
| 13 | Status selesai, berjalan, menunggu; ikon dan warna berbeda | 3.3.2 | `components/ui/status-icon.tsx`, `progress-section/stage-item.tsx` | `stage-list.test.tsx` |
| 14 | Progress bar kemajuan keseluruhan | 3.3.2 | `progress-section/overall-progress.tsx`, `components/ui/progress-bar.tsx`, `snapshot.ts` | `snapshot.test.ts` |
| 15 | Nomor kategori yang sedang diperiksa dari sepuluh | 3.3.2 | `progress-section/stage-list.tsx` | `stage-list.test.tsx` |
| 16 | Sepuluh kategori kerentanan | Tabel 3.1 | `constants/categories.ts` (menjadi tipe `Finding.category`) | Tipe |
| 17 | Gagal kompilasi: berhenti di tahap pertama, pesan kesalahan ditampilkan, tanpa laporan | 3.2.2, 3.3.1 | `progress-section/compile-error.tsx`, `state/audit-reducer.ts`, `services/mock-audit-timeline.ts` | `audit-reducer.test.ts`, `mock-audit-timeline.test.ts` |
| 18 | Laporan hanya memuat temuan yang terbukti PoC | 3.2.6, 3.3.2 | `report-section/report-section.tsx`, aturan di `docs/api-contract.md` | Kontrak |
| 19 | Jumlah kerentanan ditemukan dan sudah diperbaiki | 3.3.2 | `report-section/report-summary.tsx`, `report/report-stats.ts` | `report-stats.test.ts`, `report-section.test.tsx` |
| 20 | Perbaikan yang tidak lolos uji ulang tidak dihitung sebagai sudah diperbaiki | 3.3.2 | `report/report-stats.ts` (`countFixed`), catatan di `report-summary.tsx` | `report-stats.test.ts` |
| 21 | Tiap temuan: nomor, kategori, lokasi pada kode, alasan, status perbaikan | 3.2.6, 3.3.2 | `report-section/finding-card.tsx`, `fix-status-badge.tsx` | `report-section.test.tsx` |
| 22 | Tombol unduh berkas laporan dan kode yang sudah diperbaiki | 3.2.6, 3.3.2 | `report-section/download-actions.tsx`, `services/local-downloads.ts` | `mock-audit-service.test.ts` |
| 23 | Berkas Markdown memuat isi laporan, kode PoC, dan perubahan kode tiap temuan | 3.2.6 | `report/build-report-markdown.ts` | `build-report-markdown.test.ts` |
| 24 | Perbaikan ditulis pada salinan; kode asli tidak berubah | 3.2.5 | `content/id.ts` (`originalCodeNote`), `report/build-fixed-code-zip.ts`, aturan di `docs/api-contract.md` | Manual |
| 25 | Bagian masukan dan proses diciutkan menjadi satu baris setelah selesai | 3.3.1 | `phase-summary-row.tsx`, `upload-section/upload-section.tsx`, `progress-section/progress-section.tsx` | Manual |
| 26 | Tombol Audit proyek lain | 3.3.1 | `report-section/report-section.tsx`, `state/audit-reducer.ts` (`reset`) | `report-section.test.tsx`, `audit-reducer.test.ts` |
| 27 | Setiap proyek diproses satu kali dari awal sampai akhir | 3.2.6 | `state/audit-reducer.ts` (proyek baru ditolak saat audit berjalan) | `audit-reducer.test.ts` |
| 28 | Antarmuka Next.js; logika audit di Python | 2.2, Tabel 3.3 | `web/` (Next.js), `services/http-audit-service.ts`, `app/api/audits/`, `server/engine-proxy.ts`, `engine/` | `engine-proxy.test.ts` |
| 29 | Pemeliharaan lewat repositori GitHub | 3.1 | `site-footer.tsx`, README | Manual |
| 30 | Petunjuk pemasangan dan penggunaan | 3.1 | `README.md` | Manual |
| 31 | Kemiripan dengan Gambar 3.3 sampai 3.5 | 3.3.2 | `preview/` (`?state=siap`, `berjalan`, `selesai`) | Manual (perbandingan visual) |
| 32 | Setiap audit yang selesai disimpan otomatis ke riwayat | 3.2.6, 3.3.1 | `features/audit/services/mock-audit-service.ts` (`HistoryRecorder`), `features/history/services/mock-history-store.ts`; pada mesin asli disimpan oleh Python | `mock-audit-service.test.ts`, `mock-history-store.test.ts` |
| 33 | Audit yang gagal dikompilasi tidak disimpan ke riwayat | 3.2.6 | `mock-audit-service.ts` (hanya hasil `completed` yang direkam) | `mock-audit-service.test.ts` |
| 34 | Riwayat disimpan pada komputer pengguna (folder riwayat di dalam folder Ethernal), bukan pada server | 3.2.6, 3.3.2 | `features/history/constants.ts`, `history/components/storage-directory.tsx`, `docs/api-contract.md` | `history-page.test.tsx` |
| 35 | Halaman riwayat memuat daftar audit, terbaru lebih dulu | 3.3.2 | `history/components/history-table.tsx`, `history/services/mock-history-store.ts` | `mock-history-service.test.ts` |
| 36 | Setiap baris memuat nama proyek beserta lokasi subfolder, waktu audit, jumlah ditemukan, dan jumlah diperbaiki | 3.3.2 | `history/components/history-row.tsx`, `history/format/format-audit-time.ts`, `history/format/build-folder-name.ts` | `history-page.test.tsx`, `format-audit-time.test.ts` |
| 37 | Tombol Unduh pada setiap baris: laporan Markdown dan kode yang sudah diperbaiki dalam satu berkas ZIP | 3.3.2 | `history-row.tsx`, `history/archive/build-audit-archive.ts` | `build-audit-archive.test.ts`, `history-page.test.tsx` |
| 38 | Tombol Unduh semua: seluruh audit dalam satu berkas ZIP | 3.3.2 | `history/components/history-toolbar.tsx`, `build-audit-archive.ts` (`buildAllAuditsArchive`) | `build-audit-archive.test.ts`, `history-page.test.tsx` |
| 39 | Tombol Hapus menghapus audit dari folder riwayat | 3.3.2 | `history-row.tsx`, `history/hooks/use-history.ts`, `mock-history-store.ts` (`remove`) | `history-page.test.tsx`, `mock-history-store.test.ts` |
| 40 | Halaman menampilkan direktori penyimpanan riwayat di bawah daftar | 3.3.2 | `history/components/storage-directory.tsx` | `history-page.test.tsx` |
| 41 | Subfolder audit memuat laporan Markdown, salinan kode yang sudah diperbaiki, dan ringkasan JSON (nama proyek, waktu audit, jumlah ditemukan dan diperbaiki) | 3.2.6 | `build-audit-archive.ts` (`ringkasan.json`), aturan di `docs/api-contract.md` | `build-audit-archive.test.ts` |
| 42 | Hasil audit sebelumnya dapat diunduh kembali tanpa menjalankan ulang sistem | 3.2.6 | halaman riwayat (`mock-history-service.ts`, `http-history-service.ts`) | `mock-history-service.test.ts` |
| 43 | Kemiripan dengan Gambar 3.6 | 3.3.2 | `/riwayat?state=contoh` | Manual (perbandingan visual) |

## Hal di luar teks laporan

Elemen berikut ditambahkan untuk kelengkapan antarmuka dan perlu diketahui bila ditanyakan:

- Penanda **Terunggah** pada ringkasan masukan dan ikon panah buka-tutup pada baris yang diciutkan.
- Tombol **salin** pada lokasi kode.
- Pesan galat unggah ("Folder tidak berisi berkas Solidity") dan pesan saat layanan tidak terjangkau.
- Tampilan **tanpa temuan** (audit selesai tanpa kerentanan yang terbukti).
- Status tahap **Gagal** selain tiga status yang disebut laporan.
- Tombol unduh kode disembunyikan bila tidak ada perbaikan yang berhasil.
- Parameter pratinjau (`?state=`, `freeze`, `expand`, `demo`, `mock`) untuk tangkapan layar.
- Catatan "Audit ini tersimpan otomatis di Riwayat" (dengan tautan) di bawah laporan.
- Konfirmasi peramban sebelum **Hapus** pada halaman riwayat, karena penghapusan tidak dapat dibatalkan.
- Pesan "Memuat riwayat…", pesan gagal memuat dengan tombol coba lagi, dan tampilan riwayat kosong.
- Pada layanan mock, riwayat diisi empat audit contoh (sama dengan Gambar 3.6) dan disimpan di
  peramban; pada mesin asli riwayat berupa folder yang ditulis program Python.

## Yang belum diuji terhadap sistem nyata

`HttpAuditService`, `HttpHistoryService`, serta route `/api/audits` dan `/api/history` mengikuti
kontrak di `docs/api-contract.md`, tetapi baru diuji dengan tiruan (`engine-proxy.test.ts`).
Pengujian dengan mesin Python, termasuk penyimpanan riwayat ke folder, menunggu `engine/`.
