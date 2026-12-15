# Brief desain: website Ethernal (satu halaman, dark theme, high fidelity)

Dokumen ini adalah brief lengkap untuk merancang dan membangun antarmuka website **Ethernal**. Baca seluruhnya sebelum mulai. Semua isi, urutan, dan istilah di bawah ini berasal dari laporan skripsi, jadi jangan menambah fitur atau klaim di luar yang tertulis kecuali ditandai **opsional**.

---

## 1. Tujuan

Rancang website Ethernal sebagai **satu halaman (single page)** yang menangani semuanya, dari unggah proyek sampai membaca laporan. Hasilnya harus terlihat dan terasa seperti **website sungguhan** yang siap rilis: bukan wireframe, bukan sketsa, bukan mockup abu-abu. Tema **gelap (dark)**.

Hasil akhirnya dipakai dua kali:
1. Sebagai **antarmuka nyata** (Next.js) yang nanti disambungkan ke mesin audit Python.
2. Sebagai **gambar di skripsi** ("Gambar 3.3 Rancangan antarmuka website Ethernal"), jadi setiap keadaan halaman harus bisa ditangkap sebagai screenshot yang rapi dan konsisten.

---

## 2. Tentang produk

**Ethernal** adalah sistem audit *smart contract* token **ERC-20** berbasis website.

- Pengguna mengunggah **folder proyek smart contract** (kode Solidity).
- Sebuah **agen AI otonom** (kerangka ReAct, LLM DeepSeek V4.1 Flash) memeriksa kode untuk **sepuluh kategori kerentanan logika bisnis**, satu kategori sampai selesai sebelum kategori berikutnya.
- Setiap dugaan kerentanan **dibuktikan dengan PoC** (kode uji serangan) yang dijalankan dengan **Foundry** pada simulasi EVM lokal. Dugaan yang tidak terbukti dibuang dan **tidak** masuk laporan.
- Kerentanan yang terbukti **diperbaiki**, lalu perbaikannya **diuji ulang dengan PoC yang sama** (maksimal tiga percobaan).
- Laporan hanya memuat temuan yang terbukti.

Pengguna sasaran: pengembang token yang ingin memeriksa kontrak **sebelum diluncurkan ke jaringan publik**. Mereka teknis, tapi bukan peneliti keamanan. Bahasa antarmuka: **Bahasa Indonesia**. Istilah teknis (smart contract, PoC, Foundry, EVM, ERC-20, token) dipertahankan apa adanya.

### Sepuluh kategori yang diperiksa (nama persis, jangan diterjemahkan)
1. Approval Not Cleared
2. Risky First Deposit
3. Price Manipulation by AMM
4. Price Manipulation by Buying Tokens
5. Vote Manipulation by Flashloan
6. Front Running
7. Wrong Interest Rate Order
8. Wrong Checkpoint Order
9. Slippage
10. Unauthorized Transfer

### Lima tahap proses (nama persis, urutan tetap)
1. Prapemrosesan proyek
2. Pemeriksaan kode oleh agen
3. Pembuktian dugaan dengan PoC
4. Perbaikan kode
5. Penyusunan laporan

---

## 3. Konsep satu halaman

Satu route (`/`). Halaman terdiri dari bagian yang **muncul berurutan sesuai keadaan**, di satu tempat, tanpa pindah halaman:

```
[ Header tetap ]
[ Hero: nama, deskripsi, petunjuk penggunaan ]      <- selalu tampil
[ Bagian 1: Unggah proyek + ringkasan masukan ]     <- selalu tampil
[ Bagian 2: Proses audit (lima tahap) ]             <- muncul setelah "Mulai audit"
[ Bagian 3: Laporan ]                               <- muncul setelah audit selesai
[ Footer ]
```

Saat bagian berikutnya muncul, halaman **menggulir halus** ke bagian itu, dan bagian sebelumnya tetap terlihat (diciutkan menjadi ringkasan satu baris bila perlu) supaya konteks tidak hilang. Ada satu tombol **"Audit proyek lain"** untuk mengulang dari awal.

### Mesin keadaan (state machine)

| Keadaan | Arti | Bagian yang tampil |
|---|---|---|
| `kosong` | Belum ada unggahan | Hero, Bagian 1 (area unggah kosong) |
| `siap` | Proyek terunggah, belum dimulai | Hero, Bagian 1 (ringkasan + tombol Mulai audit) |
| `berjalan` | Audit sedang berjalan | + Bagian 2 |
| `selesai` | Audit selesai, ada temuan | + Bagian 3 (daftar temuan) |
| `selesai-nol` | Audit selesai, tidak ada temuan terbukti | + Bagian 3 (keadaan kosong) |
| `gagal-kompilasi` | Proyek gagal dikompilasi | Bagian 2 berhenti di tahap 1 dengan pesan kesalahan, **tanpa** Bagian 3 |
| `gagal-unggah` | Unggahan tidak valid | Bagian 1 menampilkan galat |

---

## 4. Isi tiap bagian (ikuti teks ini)

### 4.1 Header
- Nama **Ethernal** (logotipe teks sederhana, boleh dengan penanda kecil buatan sendiri) dan **nomor versi** sebagai badge kecil (`v1.0.0`).
- Tautan kecil **"Repositori"** (GitHub) di kanan. Tidak ada menu navigasi lain, tidak ada login.

### 4.2 Hero
- **Nama alat** besar.
- **Deskripsi singkat** (satu sampai dua kalimat). Usulan: *"Ethernal memeriksa smart contract token ERC-20, membuktikan setiap temuan dengan PoC pada simulasi EVM lokal, lalu memperbaiki dan menguji ulang kodenya."*
- **Petunjuk penggunaan** tiga langkah, ringkas:
  1. Unggah folder proyek smart contract
  2. Mulai audit dan pantau kelima tahapnya
  3. Baca laporan, lalu unduh berkas dan kode yang sudah diperbaiki

### 4.3 Bagian 1: Unggah proyek dan ringkasan masukan
- **Area unggah folder**: tarik-dan-lepas atau pilih folder. Teks bantu: *"Folder berisi kode Solidity. Library yang dibutuhkan dipasang otomatis."*
- Setelah folder terunggah, tampil **Ringkasan masukan** dengan tepat tiga baris wajib:
  - **Proyek yang diunggah** (nama folder)
  - **Jumlah kategori yang diperiksa**: `10`
  - **Jenis verifikasi**: `Dinamis dengan PoC (Foundry, simulasi EVM lokal)`
  - *(Opsional)* jumlah berkas `.sol`.
- Satu tombol utama: **"Mulai audit"**. Tombol sekunder: **"Ganti folder"**.

### 4.4 Bagian 2: Proses audit
- **Lima tahap** sebagai stepper vertikal (atau horizontal di layar lebar), masing-masing dengan **status**: `Selesai`, `Berjalan`, `Menunggu`.
- Setiap status **berbeda warna dan berbeda ikon** (jangan hanya warna). Contoh: selesai = hijau + centang, berjalan = aksen + indikator berputar/denyut halus, menunggu = abu-abu + lingkaran kosong.
- **Progress bar keseluruhan** dengan persentase.
- Tidak perlu menampilkan log mentah agen. *(Opsional: penghitung "Kategori 4 dari 10" di tahap 2, hanya bila dibutuhkan.)*
- **Keadaan gagal kompilasi**: tahap 1 berstatus `Gagal` (merah + ikon silang), tahap lain tetap `Menunggu`, proses berhenti. Tampilkan pesan: *"Proyek gagal dikompilasi, jadi pemeriksaan dihentikan dan laporan tidak disusun."* beserta **blok kode (monospace) berisi pesan kesalahan**, dan tombol **"Unggah ulang"**.

### 4.5 Bagian 3: Laporan
- Dua **kartu angka** di atas: **Kerentanan ditemukan** dan **Sudah diperbaiki**.
- Catatan kecil di bawahnya: *"Temuan yang perbaikannya belum berhasil tidak dihitung sebagai sudah diperbaiki."*
- **Daftar temuan**. Setiap temuan memuat:
  - **nomor** (`#1`, `#2`, ...)
  - **kategori** (salah satu dari sepuluh nama di atas)
  - **lokasi pada kode** (berkas dan baris, mis. `Vault.sol:128`, format monospace, ada tombol salin)
  - **alasan** dalam bahasa yang mudah dipahami (dua sampai tiga kalimat)
  - **status perbaikan**: `Diperbaiki` (kode sudah diperbaiki dan lolos uji ulang) atau `Perbaikan belum berhasil`
- **Dua tautan unduh** yang jelas:
  - **"Unduh laporan"** (berkas Markdown, memuat seluruh isi laporan beserta kode PoC dan perubahan kode)
  - **"Unduh kode yang sudah diperbaiki"**
- Tombol sekunder **"Audit proyek lain"**.
- **Keadaan nol temuan**: *"Tidak ada kerentanan yang terbukti pada sepuluh kategori yang diperiksa."* dengan catatan: *"Hasil ini hanya berlaku untuk sepuluh kategori tersebut, bukan untuk seluruh jenis kerentanan."*

### 4.6 Footer
- Satu baris: *"Kerusakan atau gangguan dapat dilaporkan melalui repositori GitHub."* (tautan). Nama LLM dan Foundry boleh disebut kecil sebagai "Dibangun dengan DeepSeek V4.1 Flash dan Foundry" **(opsional)**.

---

## 5. Arah visual

**Rasa**: produk developer/keamanan modern yang tenang dan tepercaya, setingkat Linear, Vercel, atau Sentry. Padat informasi tapi lapang, bukan landing page pemasaran. Tidak ada klise kripto (koin, roket, jaringan neon, gradien ungu-pink, kilau).

### Tema gelap
Gunakan token berikut sebagai titik awal (boleh disempurnakan, tapi pertahankan karakter dan kontras):

| Token | Usulan |
|---|---|
| `bg` (kanvas) | `#0A0B0E` |
| `surface-1` | `#101218` |
| `surface-2` | `#151821` |
| `border` | `#232733` (hairline 1px) |
| `text-primary` | `#E8EAF0` |
| `text-secondary` | `#A3A9B8` |
| `text-muted` | `#6B7280` |
| `accent` | satu warna aksen tunggal (usulan: biru-indigo `#6E7BFF`) |
| `success` | hijau (`#3FB950`) |
| `running` | memakai warna aksen |
| `waiting` | abu-abu (`text-muted`) |
| `danger` | merah (`#F85149`) |
| `warning` | ambar (`#D29922`), untuk "Perbaikan belum berhasil" |

Aturan:
- **Satu warna aksen saja.** Warna status hanya untuk status.
- Tanpa gradien tebal, tanpa bayangan besar. Elevasi lewat selisih `surface` dan border tipis. Gradien sangat halus hanya boleh di latar hero, bila perlu.
- Lingkar sudut konsisten (usulan 8px kontrol, 12px kartu).
- Semua status harus terbaca tanpa warna (ikon dan label teks wajib).

### Tipografi
- Sans modern untuk antarmuka (Inter atau Geist), **monospace** (JetBrains Mono atau Geist Mono) untuk lokasi kode, pesan kesalahan, dan nama berkas.
- Skala jelas: judul hero besar, judul bagian sedang, isi 15 sampai 16px, keterangan 12 sampai 13px.
- Kalimat tombol dan judul **sentence case**, verba di depan, tanpa tanda titik. Teks bantu dan isi boleh diakhiri titik.

### Layout
- Lebar konten maksimum sekitar **1120px**, di tengah. Desktop dulu (1440), lalu tablet (768), lalu ponsel (390).
- Header ramping dan menempel di atas. Jarak antarbagian lapang (64 sampai 96px di desktop).
- Ponsel: semua bagian bertumpuk satu kolom, stepper jadi vertikal, kartu angka bersebelahan dua kolom bila muat.

### Gerak (halus, fungsional)
- Transisi antarkeadaan 150 sampai 250ms. Indikator "berjalan" berdenyut pelan.
- Hormati `prefers-reduced-motion` (matikan animasi, tetap tampilkan status).
- Tidak ada animasi dekoratif yang mengganggu tangkapan layar.

### Aksesibilitas
- Kontras teks minimal WCAG AA pada tema gelap.
- Semua kontrol bisa dioperasikan dengan keyboard, fokus terlihat jelas.
- Area unggah punya padanan tombol "Pilih folder" (bukan hanya tarik-dan-lepas).
- Status proses diumumkan lewat `aria-live` (sopan), progress bar memakai `role="progressbar"` dengan nilai.

---

## 6. Yang harus dibangun

**Teknologi**: Next.js (App Router), TypeScript, Tailwind CSS. Komponen UI boleh memakai shadcn/ui atau Radix bila perlu. Tanpa panggilan jaringan nyata: semua data dari **lapisan mock** yang terpisah rapi, supaya nanti mudah diganti dengan API Python.

### Mode tangkap layar (wajib, untuk gambar skripsi)
Halaman membaca parameter `?state=` sehingga setiap keadaan bisa dibuka langsung dan stabil:

```
/?state=kosong
/?state=siap
/?state=berjalan
/?state=selesai
/?state=selesai-nol
/?state=gagal-kompilasi
/?state=gagal-unggah
```

Keadaan `berjalan` harus bisa dibekukan di satu titik (tahap 1 selesai, tahap 2 berjalan, progress sekitar 30%) lewat parameter tambahan, mis. `&freeze=1`, agar tangkapan layar tidak berubah-ubah. Tanpa parameter `state`, halaman berperilaku normal dan **mensimulasikan** alur penuh dari `kosong` sampai `selesai` saat pengguna memakainya.

### Kontrak data (mock, siap dihubungkan ke Python)

```ts
type StatusTahap = "menunggu" | "berjalan" | "selesai" | "gagal";

interface Tahap {
  id: 1 | 2 | 3 | 4 | 5;
  nama: string;            // salah satu dari lima nama tahap
  status: StatusTahap;
}

interface Temuan {
  nomor: number;
  kategori: string;        // salah satu dari sepuluh kategori
  lokasi: { berkas: string; baris: number };
  alasan: string;
  statusPerbaikan: "diperbaiki" | "belum-berhasil";
}

interface Audit {
  id: string;
  keadaan: "siap" | "berjalan" | "selesai" | "gagal-kompilasi";
  proyek: { nama: string; jumlahBerkasSol?: number };
  kategoriDiperiksa: 10;
  jenisVerifikasi: "dinamis-poc";
  tahap: Tahap[];
  kemajuanPersen: number;  // 0 sampai 100
  pesanKompilasi?: string; // hanya bila gagal-kompilasi
  laporan?: {
    ditemukan: number;
    diperbaiki: number;    // hanya status "diperbaiki"
    temuan: Temuan[];
    urlLaporanMd: string;
    urlKodeDiperbaiki: string;
  };
}
```

Aturan hitung yang harus dipatuhi UI: `diperbaiki` = jumlah temuan berstatus `diperbaiki` saja. Temuan `belum-berhasil` tetap terhitung sebagai ditemukan, tidak sebagai diperbaiki. ID audit disimpan di URL (mis. `?audit=<id>`) supaya muat ulang halaman tidak menghilangkan hasil.

### Data contoh (untuk keadaan `selesai`)

| # | Kategori | Lokasi | Status |
|---|---|---|---|
| 1 | Price Manipulation by AMM | `Vault.sol:128` | Diperbaiki |
| 2 | Unauthorized Transfer | `Token.sol:77` | Diperbaiki |
| 3 | Slippage | `Router.sol:54` | Perbaikan belum berhasil |

Hasil: ditemukan **3**, sudah diperbaiki **2**. Tulis `alasan` yang masuk akal dan ringkas untuk tiap temuan (mis. #1: harga dihitung langsung dari cadangan pool sehingga dapat dimanipulasi dengan satu transaksi besar). Tandai bahwa ini **data contoh**, bukan hasil audit sungguhan.

Contoh pesan untuk `gagal-kompilasi` (blok monospace):

```
Error: Compiler run failed:
  --> src/Vault.sol:42:9:
   |
42 |         uint256 shares = amount.mul(totalSupply()).div(pool);
   |                          ^^^^^^^^^^ Member "mul" not found or not visible
```

---

## 7. Yang jangan dilakukan

- Jangan menambah halaman, rute, atau navigasi lain. Satu halaman saja.
- Jangan membuat login, akun, riwayat audit, dasbor, harga, paket berlangganan, atau testimoni.
- Jangan menampilkan angka performa (presisi, recall, F1), biaya LLM, atau klaim "paling akurat". Itu bukan fungsi halaman ini.
- Jangan menampilkan log mentah proses agen atau isi PoC di halaman (itu ada di berkas unduhan).
- Jangan memakai emoji, ilustrasi koin atau blockchain klise, atau gambar stok.
- Jangan mengubah nama kategori, nama tahap, atau istilah status.
- Jangan menyembunyikan status hanya di balik warna.

---

## 8. Yang harus diserahkan

1. **Proyek Next.js** yang bisa dijalankan (`npm install`, `npm run dev`), dengan struktur rapi: komponen terpisah per bagian, lapisan mock di `lib/`, token desain di satu tempat (CSS variables atau konfigurasi Tailwind).
2. **Semua keadaan** pada bagian 3 bisa dibuka lewat `?state=`, tampil benar di **1440px, 768px, dan 390px**.
3. **Screenshot** tiap keadaan (desktop 1440 lebar, plus satu tangkapan halaman penuh untuk `selesai`) di folder `docs/screenshots/`, siap dipakai sebagai gambar skripsi.
4. **README singkat**: cara menjalankan, daftar parameter `?state=`, dan di mana lapisan mock diganti dengan API Python.
5. Ringkasan **keputusan desain** (satu paragraf): pilihan aksen, tipografi, dan alasan struktur bagian.

### Daftar periksa penerimaan
- [ ] Satu route, bagian muncul berurutan, tanpa pindah halaman
- [ ] Tema gelap konsisten, satu warna aksen, kontras AA
- [ ] Lima tahap bernama persis, dan empat status (`menunggu`, `berjalan`, `selesai`, `gagal`) masing-masing punya ikon dan warna berbeda
- [ ] Progress bar keseluruhan terlihat dan dapat diakses
- [ ] Kartu angka mengikuti aturan hitung (diperbaiki hanya status `diperbaiki`)
- [ ] Setiap temuan menampilkan nomor, kategori, lokasi, alasan, status perbaikan
- [ ] Dua tautan unduh jelas dan terpisah
- [ ] Keadaan `selesai-nol`, `gagal-kompilasi`, dan `gagal-unggah` dirancang, bukan dilewati
- [ ] `?state=` dan `&freeze=1` menghasilkan tangkapan layar yang stabil
- [ ] Responsif 1440, 768, 390 tanpa elemen terpotong
- [ ] Tidak ada fitur, halaman, atau klaim di luar brief ini
