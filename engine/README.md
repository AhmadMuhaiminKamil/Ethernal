# Engine

Mesin audit Python Ethernal. Mesin menjalankan lima tahap pada Gambar 3.2 laporan dan menyediakan
endpoint pada [../docs/api-contract.md](../docs/api-contract.md) untuk website
(`NEXT_PUBLIC_AUDIT_SERVICE=http`).

| Tahap | Dikerjakan oleh | Modul |
|---|---|---|
| 1 Prapemrosesan proyek | program: buka arsip, pasang pustaka (npm, submodule git, forge-std), `forge build` | `workspace.py` |
| 2 Pemeriksaan kode oleh agen | LLM, kerangka ReAct dengan alat `find_candidate_functions`, `read_code`, `search_code`, `submit_conclusion` | `agent.py`, `categories.py` |
| 3 Pembuktian dugaan dengan PoC | LLM menulis PoC Foundry, program menjalankannya **satu kali** | `verification.py`, `foundry.py` |
| 4 Perbaikan kode | LLM menulis perbaikan, program menguji ulang dengan PoC yang sama, paling banyak 3 percobaan | `verification.py` |
| 5 Penyusunan laporan | LLM menulis alasan, program menyusun Markdown dan menyimpan riwayat | `report.py`, `history.py` |

LLM: **DeepSeek V4.1 Flash** (nama model API `deepseek-flash`, dilayani DeepSeek-V4.1-Flash-1017)
dengan tingkat penalaran `high`.

## Prasyarat

- [uv](https://docs.astral.sh/uv/) (memasang Python 3.14 otomatis)
- [Foundry](https://getfoundry.sh) (`forge` pada PATH)
- git (mengunduh forge-std sekali ke `engine/.cache/`)
- Node.js dan npm, bila proyek yang diaudit memakai `package.json` (mis. proyek Hardhat)
- Kunci API DeepSeek

## Memasang dan menjalankan

```bash
cd engine
uv sync
cp .env.example .env      # lalu isi DEEPSEEK_API_KEY
uv run ethernal-engine serve
```

Server berjalan di http://127.0.0.1:8000 (`GET /health` menunjukkan apakah mesin siap). Lalu pada
`web/.env.local` atur `NEXT_PUBLIC_AUDIT_SERVICE=http` dan `ENGINE_URL=http://127.0.0.1:8000`.

Audit satu folder dari terminal tanpa website (dipakai untuk evaluasi pada proyek uji):

```bash
uv run ethernal-engine audit path/ke/proyek --nama token-uji
```

## Aturan hasil

- Hasil eksekusi PoC dikelompokkan menjadi **terbukti** (seluruh assertion lolos), **tidak
  terbukti** (assertion gagal), dan **tidak dapat diverifikasi** (PoC tidak ditulis, gagal
  dikompilasi, atau berhenti karena kesalahan selain assertion). Setiap assertion PoC wajib
  memakai pesan berawalan `ETHERNAL_ASSERT:` agar kegagalan assertion dapat dibedakan dari revert.
- Laporan hanya memuat dugaan terbukti. Perbaikan berstatus `fixed` hanya bila kode tetap dapat
  dikompilasi dan PoC yang sama gagal.
- Kode asli tidak diubah: PoC dan perbaikan dikerjakan pada salinan di `engine/.work/<id>/`.
- Hanya PoC Ethernal (`test/ethernal/`) yang dikompilasi sebagai pengujian; pengujian dan skrip
  bawaan proyek tidak ikut.

- Proyek non-Foundry (Brownie, Hardhat, arsip lepas) mendapat `foundry.toml` buatan mesin.
  Import yang tidak relatif (mis. `interfaces/IFoo.sol`) diselesaikan otomatis menjadi
  remapping. Berkas yang import-nya tidak ada di proyek dilewati dan dicatat di log. Proyek
  Foundry tetap memakai konfigurasinya sendiri.
- Penghematan token tanpa mengubah hasil: kategori tanpa kandidat kondisi 1 tidak diperiksa LLM
  (dugaan di luar kandidat selalu ditolak), dan pemanggilan alat yang sama persis tidak
  mengirim ulang isinya.
- Kegagalan satu permintaan LLM tidak menghentikan audit: dugaannya menjadi tidak dapat
  diverifikasi atau perbaikannya belum berhasil, dan galatnya tercatat di log.

## Peta kode

Urutan membaca yang disarankan mengikuti jalannya satu audit:

| Berkas | Isi, dalam bahasa sederhana |
|---|---|
| `cli.py` | Pintu masuk perintah `serve` dan `audit`; memeriksa kesiapan (kunci API, forge, git). |
| `api.py` | Alamat-alamat HTTP yang dipanggil website (unggah, status, unduh, riwayat). |
| `pipeline.py` | Pengatur lima tahap: memanggil tahap 1 sampai 5 berurutan dan mencatat log. |
| `workspace.py` | Tahap 1: membuka ZIP, menyalin proyek, memasang pustaka, membuat `foundry.toml`. |
| `imports.py` | Tahap 1: mencari berkas tujuan setiap `import` lalu menyusun remapping. |
| `solidity.py` | Membaca kode Solidity: daftar berkas proyek dan fungsi beserta nomor barisnya. |
| `categories.py` | Sepuluh kategori GPTScan: penyaring kondisi 1, kondisi lanjutan, tujuan PoC. |
| `agent.py` | Tahap 2: agen ReAct, alat-alatnya, dan pemeriksaan dugaan terhadap kondisi 1. |
| `prompts.py` | Seluruh teks perintah yang dikirim ke LLM. |
| `llm.py` | Klien DeepSeek: kirim pesan, baca jawaban streaming, coba ulang bila gagal. |
| `verification.py` | Tahap 3 dan 4: minta PoC, jalankan, minta perbaikan, uji ulang (maks. 3 kali). |
| `foundry.py` | Menjalankan `forge build` dan `forge test`, lalu mengelompokkan hasil PoC. |
| `report.py` | Tahap 5: menyusun laporan Markdown dan nama berkas unduhan. |
| `history.py` | Menyimpan, menampilkan, mengarsipkan, dan menghapus folder `riwayat/`. |
| `schemas.py` | Bentuk data JSON yang dikirim ke website dan perhitungan persen kemajuan. |
| `config.py` | Membaca pengaturan dari `engine/.env`. |

## Riwayat

Setiap audit yang selesai disimpan ke `riwayat/` di folder Ethernal (bukan ke server), satu
subfolder per audit:

```text
riwayat/2026-12-02_1432_token-erc20-uji/
├─ laporan-token-erc20-uji.md
├─ kode-diperbaiki/        salinan proyek dengan perbaikan yang berhasil
├─ ringkasan.json          projectName, auditedAt, foundCount, fixedCount
└─ log-proses.json         jejak agen, kelompok hasil setiap PoC, percobaan perbaikan, token
```

`log-proses.json` memuat jumlah dugaan per kelompok hasil PoC yang dibutuhkan pada evaluasi
(subbab 3.2.7) dan tidak ikut dalam unduhan ZIP.

## Pengembangan

```bash
uv run pytest        # tes memakai LLM dan Foundry palsu, tanpa jaringan
uv run ruff check src tests && uv run ruff format src tests
```
