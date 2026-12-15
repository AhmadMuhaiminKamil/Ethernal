# Arsitektur dan konvensi kode

## Gambaran

Website Next.js terdiri atas dua halaman: **audit** (`/`) dan **riwayat** (`/riwayat`), dipilih lewat
tautan pada bagian atas halaman. Seluruh proses audit berlangsung pada halaman audit. Seluruh
logika audit dan penyimpanan riwayat tetap berada di mesin Python; website hanya mengunggah proyek,
menampilkan kemajuan, menyajikan hasil, dan menampilkan daftar riwayat. Kedua sisi berbicara lewat
kontrak yang dijelaskan di [api-contract.md](api-contract.md).

```text
Peramban ── Next.js (web/) ── /api/audits, /api/history ──► Mesin Python (engine/)
              │  layanan mock (data contoh)                   agen ReAct + Foundry
              └─ layanan http (mesin asli)                    folder riwayat/ di komputer pengguna
```

## Struktur `web/src`

```text
src/
├─ app/                      routing saja, sengaja tipis
│  ├─ layout.tsx, page.tsx (audit), globals.css (token desain)
│  ├─ riwayat/page.tsx       halaman riwayat
│  └─ api/audits, api/history  route handler: proxy ke mesin Python
├─ features/audit/           seluruh logika halaman audit
│  ├─ components/            tampilan: hero, upload-section, progress-section, report-section
│  ├─ constants/             sepuluh kategori dan lima tahap (sumber: laporan)
│  ├─ fixtures/              data contoh (proyek, laporan, galat kompilasi)
│  ├─ hooks/                 use-audit-session, use-scroll-on-phase-change
│  ├─ preview/               parameter ?state= untuk tangkapan layar
│  ├─ project/               validasi dan pembacaan folder yang diunggah
│  ├─ report/                aturan hitung, berkas Markdown, arsip kode
│  ├─ services/              kontrak AuditService, mock, http
│  ├─ state/                 mesin keadaan halaman (reducer)
│  ├─ snapshot.ts            pembuat potret keadaan dan hitung kemajuan
│  └─ types.ts
├─ features/history/         halaman riwayat
│  ├─ components/            history-page, history-table, history-row, history-toolbar, storage-directory
│  ├─ archive/               berkas ZIP satu audit dan seluruh audit
│  ├─ format/                format waktu audit dan nama subfolder
│  ├─ fixtures/              empat audit contoh (sama dengan Gambar 3.6)
│  ├─ hooks/                 use-history (muat, unduh, hapus)
│  ├─ preview/               ?state=contoh | kosong
│  └─ services/              kontrak HistoryService, mock (peramban), http, penyimpanan mock
├─ components/
│  ├─ ui/                    button, badge, card, progress-bar, status-icon, code-chip
│  └─ layout/                site-header, site-footer, page-section
├─ content/id.ts             semua teks antarmuka (Bahasa Indonesia)
├─ config/site.ts            nama, versi, tautan repositori
├─ hooks/                    hook umum (salin ke papan klip)
├─ lib/                      fungsi kecil umum (cn, slugify, save-file)
└─ server/                   kode khusus server (proxy ke mesin)
```

## Alur data

1. `use-audit-session` memegang satu `AuditState` lewat `audit-reducer`.
2. Memilih folder memanggil `inspectProject`; hasilnya `ready` atau `upload-error`.
3. **Mulai audit** memanggil `AuditService.startAudit`, yang mengirim potret (`AuditSnapshot`).
4. Reducer mengubah potret menjadi fase `running`, `compile-failed`, atau `completed`.
5. Komponen hanya membaca `AuditState` dan menampilkannya.

Fase halaman: `empty` → `ready` → `running` → `completed`, dengan cabang `upload-error` dan
`compile-failed`. Setiap fase hanya memuat data yang pasti ada di fase itu.

## Riwayat

Saat audit selesai, mesin Python menyimpannya ke folder `riwayat/` (bukan ke server). Pada layanan
mock, `MockAuditService` merekam audit yang selesai ke `MockHistoryStore` (`localStorage`), sehingga
halaman riwayat dapat didemokan tanpa mesin. Audit yang gagal dikompilasi tidak direkam. Halaman
riwayat membaca lewat kontrak `HistoryService` (daftar, hapus, unduh satu, unduh semua), dengan dua
implementasi seperti layanan audit.

## Layanan audit

`AuditService` adalah kontrak tunggal. `MockAuditService` memutar urutan potret contoh
(`mock-audit-timeline.ts`, fungsi murni sehingga mudah diuji). `HttpAuditService` mengunggah arsip
proyek, memantau status, dan mengambil unduhan lewat `/api/audits`. Pilihan layanan diatur oleh
`NEXT_PUBLIC_AUDIT_SERVICE`; komponen tidak berubah.

## Konvensi

**Penamaan**
- File dan folder `kebab-case` (`finding-card.tsx`). Komponen `PascalCase`, fungsi dan variabel
  `camelCase`, konstanta `UPPER_SNAKE_CASE`, tipe `PascalCase`.
- Satu komponen per file; nama file sama dengan nama komponen. Tes berdampingan dengan kodenya
  (`finding-card.test.tsx`).
- Identifier kode berbahasa Inggris. Teks yang tampil ke pengguna ada di `content/id.ts`.

**Kode**
- TypeScript `strict` dan `noUncheckedIndexedAccess`; tanpa `any`; hanya *named export* (kecuali
  halaman Next.js yang mewajibkan *default export*).
- Komponen hanya menampilkan. Logika berada di `state/`, `hooks/`, `services/`, dan `report/`.
- Komponen sekitar 100 baris atau kurang; fungsi sekitar 30 baris atau kurang.
- Komentar menjelaskan alasan, bukan mengulang kode.
- ESLint dan Prettier otomatis. Pesan *commit* mengikuti Conventional Commits (`feat:`, `fix:`,
  `docs:`).

**Desain**
- Tema gelap tunggal dengan satu warna aksen. Token berada di `app/globals.css`.
- Status tidak hanya dibedakan lewat warna: setiap status punya ikon dan teks sendiri.
- Hormati `prefers-reduced-motion`; `?freeze=1` mematikan semua animasi.
