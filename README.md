# Ethernal

Sistem audit *smart contract* token ERC-20 berbasis website. Agen AI memeriksa kode untuk sepuluh
kategori kerentanan, membuktikan temuan dengan PoC di Foundry, lalu memperbaikinya.

## Kebutuhan sistem

| Kebutuhan | Versi | Keterangan |
|---|---|---|
| Node.js | 24 atau lebih baru | Menjalankan website |
| Python | 3.14 | Dipasang otomatis oleh uv |
| [uv](https://docs.astral.sh/uv/) | Terbaru | Memasang pustaka Python |
| [Foundry](https://getfoundry.sh) | Diuji pada 1.9.0 | Mengompilasi kode dan menjalankan PoC |
| git | Terbaru | Mengunduh repositori dan pustaka pengujian |
| Kunci API DeepSeek | - | Model DeepSeek V4.1 Flash |

**Solidity:** proyek yang diaudit sebaiknya memakai versi 0.6.2 sampai 0.8.x. Kompiler dipasang
otomatis oleh Foundry sesuai versi pada proyek. Berkas dengan versi di bawah 0.6.2 tidak dapat
diimpor langsung oleh PoC, sehingga pembuktiannya terbatas.

## Memasang

```bash
git clone https://github.com/AhmadMuhaiminKamil/Ethernal.git
cd Ethernal
```

Pasang Mesin Audit:

```bash
cd engine
uv sync
cp .env.example .env
```

Pasang website dari folder utama Ethernal:

```bash
cd web
npm install
cp .env.example .env.local
```

## Mengatur kunci API

1. Buat kunci API di [platform.deepseek.com](https://platform.deepseek.com).
2. Isi pada `engine/.env`:

   ```text
   DEEPSEEK_API_KEY=kunci_api_anda
   ```

3. Hubungkan website ke Mesin Audit pada `web/.env.local`:

   ```text
   NEXT_PUBLIC_AUDIT_SERVICE=http
   ENGINE_URL=http://127.0.0.1:8000
   ```

Kedua berkas tersebut tidak ikut masuk ke repositori. Jangan membagikan kunci API.

## Menjalankan

Gunakan dua terminal, keduanya dibuka dari folder utama Ethernal.

**Terminal 1, Mesin Audit:**

```bash
cd engine
uv run ethernal-engine serve
```

**Terminal 2, website:**

```bash
cd web
npm run dev
```

Buka http://localhost:3000.

Untuk mencoba tampilan dengan data contoh tanpa kunci API, gunakan `NEXT_PUBLIC_AUDIT_SERVICE=mock`
dan jalankan website saja.

## Cara memakai

1. Unggah folder proyek *smart contract*, lalu klik **Mulai audit**.
2. Pantau kelima tahap audit.
3. Baca laporan, lalu unduh laporan dan kode yang sudah diperbaiki.
4. Buka halaman **Riwayat** untuk melihat audit sebelumnya.

Audit mengirim kode proyek ke API DeepSeek dan memakai saldo kunci API. Hasilnya disimpan di folder
`riwayat/` pada komputer pengguna.

Penjelasan lengkap Mesin Audit ada di [engine/README.md](engine/README.md).
