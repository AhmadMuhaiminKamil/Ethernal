# Ethernal

Ethernal adalah sistem audit *smart contract* token ERC-20 berbasis website. Pengguna mengunggah
folder proyek, lalu sebuah agen AI memeriksa kode untuk sepuluh kategori kerentanan logika bisnis,
membuktikan setiap dugaan dengan PoC pada simulasi EVM lokal (Foundry), memperbaiki temuan yang
terbukti, dan menguji ulang perbaikannya dengan PoC yang sama. Laporan hanya memuat temuan yang
terbukti.

Repositori ini memuat antarmuka website (`web/`) dan mesin audit Python (`engine/`) yang memakai
LLM DeepSeek V4.1 Flash.

## Struktur

```text
ethernal/
├─ docs/       kontrak API, arsitektur, keterlacakan laporan ke website, brief desain
├─ web/        website Next.js (antarmuka)
├─ engine/     mesin audit Python (agen ReAct, PoC Foundry, perbaikan, riwayat)
└─ riwayat/    riwayat audit, dibuat mesin pada komputer pengguna
```

Struktur dan alasan pembagiannya ada di [docs/architecture.md](docs/architecture.md).

## Memasang dan menjalankan

Prasyarat: Node.js 24 atau lebih baru. Untuk audit sungguhan juga: uv, Foundry, git, dan kunci
API DeepSeek (lihat [engine/README.md](engine/README.md)).

```bash
cd web
npm install
cp .env.example .env.local
npm run dev
```

Buka http://localhost:3000. Pada konfigurasi bawaan, website memakai **layanan mock**: audit
disimulasikan dengan data contoh sehingga seluruh alur dapat dicoba tanpa mesin Python.

Untuk audit sungguhan, jalankan mesin pada terminal lain:

```bash
cd engine
uv sync
cp .env.example .env    # isi DEEPSEEK_API_KEY
uv run ethernal-engine serve
```

lalu pada `web/.env.local` atur `NEXT_PUBLIC_AUDIT_SERVICE=http` dan
`ENGINE_URL=http://127.0.0.1:8000`, dan jalankan ulang `npm run dev`.

## Cara memakai

1. Buka website, lalu seret folder proyek *smart contract* ke area unggah atau klik **Pilih folder**.
2. Periksa ringkasan masukan, lalu klik **Mulai audit**.
3. Pantau kelima tahap pada bagian proses.
4. Baca laporan, lalu unduh berkas laporan (Markdown) dan kode yang sudah diperbaiki.

Bila proyek gagal dikompilasi, proses berhenti pada tahap pertama dan halaman menampilkan pesan
kesalahan tanpa laporan. Klik **Audit proyek lain** untuk mengulang dari awal.

### Riwayat

Setiap audit yang selesai disimpan otomatis (audit yang gagal dikompilasi tidak disimpan). Buka
tautan **Riwayat** di bagian atas halaman (`/riwayat`) untuk melihat daftar audit dari yang
terbaru, lalu:

- **Unduh** pada sebuah baris: laporan Markdown dan kode yang sudah diperbaiki dari audit itu dalam
  satu berkas ZIP.
- **Unduh semua**: seluruh audit dalam satu berkas ZIP.
- **Hapus**: menghapus audit itu dari riwayat.

Dengan mesin Python, riwayat berupa folder `riwayat/` di dalam folder Ethernal pada komputer ini dan
tidak dikirim ke server. Pada layanan mock (bawaan), riwayat contoh disimpan di peramban.

## Konfigurasi

| Variabel | Fungsi | Bawaan |
|---|---|---|
| `NEXT_PUBLIC_AUDIT_SERVICE` | `mock` (data contoh) atau `http` (mesin Python) | `mock` |
| `NEXT_PUBLIC_REPOSITORY_URL` | Tautan repositori di header dan footer | `https://github.com/AhmadMuhaiminKamil/Ethernal` |
| `ENGINE_URL` | Alamat mesin Python (dibaca server, wajib bila `http`) | kosong |

## Tampilan pratinjau (untuk tangkapan layar)

Setiap keadaan halaman dapat dibuka langsung lewat parameter alamat:

| Parameter | Isi |
|---|---|
| `?state=kosong` `siap` `berjalan` `selesai` `selesai-nol` `gagal-kompilasi` `gagal-unggah` | Keadaan awal halaman |
| `&freeze=1` | Matikan animasi agar tangkapan layar stabil |
| `&expand=1` | Buka semua bagian yang diciutkan |
| `&demo=0` | Sembunyikan penanda "Data contoh" |
| `?mock=selesai` `selesai-nol` `gagal-kompilasi` | Hasil yang dimainkan layanan mock saat audit dijalankan |

Contoh: `http://localhost:3000/?state=selesai&expand=1&freeze=1&demo=0`

Halaman riwayat (`/riwayat`):

| Parameter | Isi |
|---|---|
| `?state=contoh` | Empat audit contoh tetap (sama dengan Gambar 3.6), tidak disimpan |
| `?state=kosong` | Riwayat kosong |
| `&freeze=1`, `&demo=0` | Sama seperti di halaman audit |

Contoh: `http://localhost:3000/riwayat?state=contoh&freeze=1&demo=0`

## Skrip

Jalankan dari folder `web/`.

| Perintah | Fungsi |
|---|---|
| `npm run dev` | Server pengembangan |
| `npm run build` / `npm start` | Build dan jalankan produksi |
| `npm test` | Seluruh tes (Vitest) |
| `npm run lint` | ESLint |
| `npm run typecheck` | Pemeriksaan tipe TypeScript |
| `npm run format` | Rapikan kode dengan Prettier |

## Melaporkan kerusakan atau gangguan

Laporkan kerusakan atau gangguan melalui *issue* pada repositori GitHub proyek ini. Laporan itu
menjadi bahan perbaikan pada versi berikutnya.

## Dokumentasi

- [Arsitektur dan konvensi kode](docs/architecture.md)
- [Kontrak API web dan mesin Python](docs/api-contract.md)
- [Keterlacakan: laporan skripsi ke website](docs/requirements-traceability.md)
- [Brief desain](docs/design-brief.md)
