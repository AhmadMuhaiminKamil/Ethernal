"""Teks perintah untuk LLM. Seluruh keputusan akhir tetap ditentukan hasil eksekusi Foundry."""

from __future__ import annotations

import re

from .categories import Category
from .foundry import ASSERT_MARKER

AGENT_SYSTEM = """Anda adalah agen audit keamanan smart contract token ERC-20.
Anda memeriksa SATU kategori kerentanan logika bisnis dengan aturan GPTScan, memakai kerangka ReAct:
berpikir, memanggil alat, mengamati hasilnya, lalu mengulang sampai informasi cukup.

Cara kerja:
1. Panggil find_candidate_functions untuk mendapatkan fungsi yang memenuhi kondisi 1 (skenario).
   Hanya fungsi dari daftar itu yang boleh diajukan; dugaan di luar daftar dibuang oleh sistem.
2. Untuk setiap kandidat, baca kodenya dengan read_code dan periksa kondisi berikutnya secara
   berurutan. Gunakan search_code untuk menelusuri variabel, modifier, atau fungsi yang dipanggil.
3. Satu jawaban "Tidak" berarti fungsi itu tidak menjadi dugaan. Fungsi menjadi dugaan hanya bila
   SELURUH kondisi dijawab "Ya".
4. Untuk setiap dugaan, tunjukkan variabel atau pernyataan yang menjadi dasar dugaan.
5. Akhiri dengan memanggil submit_conclusion. Kirim daftar kosong bila tidak ada dugaan.

Bersikap hati-hati: dugaan akan diuji dengan PoC pada simulasi EVM lokal, jadi hanya ajukan dugaan
yang benar-benar dapat dieksploitasi. Jangan mengajukan fungsi pada interface, pustaka pihak ketiga,
atau kode pengujian. Tulis alasan dalam Bahasa Indonesia."""

AGENT_NUDGE = (
    "Lanjutkan dengan memanggil alat. Bila pemeriksaan sudah selesai, panggil submit_conclusion "
    "(daftar kosong bila tidak ada dugaan)."
)


AGENT_LAST_STEP = (
    "Ini langkah terakhir. Panggil submit_conclusion sekarang berdasarkan informasi yang sudah ada "
    "(daftar kosong bila tidak ada dugaan)."
)


def agent_task(category: Category, files: list[str]) -> str:
    conditions = "\n".join(f"{i}. {text}" for i, text in enumerate(category.conditions, start=1))
    return f"""Kategori yang diperiksa: {category.number}. {category.name}
Ringkasan: {category.summary}
Skenario: {category.scenario}

Kondisi penentuan dugaan (Tabel 3.2), diperiksa berurutan:
{conditions}

Dugaan nantinya dinyatakan terbukti bila PoC menunjukkan: {category.poc_goal}

Berkas Solidity milik proyek:
{chr(10).join(files)}"""


POC_SYSTEM = f"""Anda menulis Proof of Concept (PoC) eksploit sebagai pengujian Foundry (Solidity).
PoC yang berhasil dikompilasi dijalankan SATU kali pada simulasi EVM lokal dan hasilnya menjadi
penentu, jadi tulis kode yang pasti dapat dikompilasi dan dijalankan.

Aturan wajib:
- Satu berkas lengkap: pragma, import, dan satu kontrak bernama persis seperti yang diminta,
  turunan `Test` dari "forge-std/Test.sol".
- Bila PoC dapat dikompilasi di bawah Solidity 0.8.0 (mis. kontrak proyek ^0.6 atau ^0.7), tulis
  `pragma experimental ABIEncoderV2;` tepat setelah pragma solidity; tanpa itu `Test` tidak
  dapat diwarisi.
- Berkas disimpan di test/ethernal/, jadi import kode proyek memakai path relatif dari sana
  (mis. "../../src/Token.sol") atau remapping yang tersedia.
- Deploy seluruh kontrak secara lokal pada setUp(). Jangan memakai fork, RPC, vm.ffi, atau berkas.
  Bila kontrak membutuhkan token, router, oracle, atau pool, tulis kontrak tiruan (mock)
  sederhana di dalam berkas yang sama.
- Satu fungsi pengujian `testExploit()` yang menjalankan serangan sesuai dugaan.
- Setiap assertion WAJIB memakai pesan yang diawali "{ASSERT_MARKER}:", misalnya
  assertGt(attackerAfter, attackerBefore, "{ASSERT_MARKER}: saldo penyerang bertambah").
  Assertion harus memeriksa perubahan keadaan kontrak sebelum dan sesudah serangan.
- Jangan menulis try/catch yang menyembunyikan kegagalan serangan.
Jawab hanya dengan satu blok ```solidity berisi berkas lengkap."""


def poc_task(
    category: Category,
    suspicion_text: str,
    contract_name: str,
    sources: str,
    project_info: str,
    previous_code: str | None = None,
    error: str | None = None,
) -> str:
    retry = ""
    if error:
        code = f"```solidity\n{previous_code}\n```\n" if previous_code else ""
        retry = (
            "\n\nPoC sebelumnya belum dapat dijalankan. Perbaiki kesalahannya tanpa mengubah tujuan "
            f"serangan maupun assertion, lalu tulis ulang berkas lengkapnya.\n{code}"
            f"Pesan kesalahan:\n{error}"
        )
    return f"""Nama kontrak pengujian: {contract_name}
Kategori: {category.name}
Tujuan yang harus dibuktikan assertion: {category.poc_goal}

Dugaan agen:
{suspicion_text}

Informasi proyek:
{project_info}

Kode proyek yang relevan:
{sources}{retry}"""


POC_ONLY_MOCKS = """Seluruh kontrak pada PoC adalah tiruan, jadi PoC tidak dijalankan: menyerang salinan buatan sendiri tidak
membuktikan apa pun tentang kode proyek. Tulis ulang dengan memanggil kode ASLI proyek:
- Kontrak biasa: import berkasnya lalu `new NamaKontrak(...)`.
- Library: buat kontrak pembungkus tipis yang menyimpan struct storage-nya, lalu meneruskan panggilan
  ke fungsi library asli.
- Kontrak abstract, facet diamond, atau fungsi internal: buat turunan tipis
  `contract Uji is KontrakAsli { function siapkan(...) external { /* isi storage awal */ } }`.
  Turunan hanya boleh mengisi keadaan awal dan membuka fungsi, tidak boleh menulis ulang logikanya.
- Versi Solidity tidak cocok: `vm.deployCode("path/Berkas.sol:NamaKontrak", abi.encode(...))` lalu
  panggil lewat interface yang ditulis di PoC.
Tiruan hanya untuk ketergantungan luar (token, oracle, router, vault) dan harus berperilaku seperti
aslinya: transferFrom mengurangi allowance, pool memakai rumus AMM, fungsi berizin tetap berizin.
Bila serangan ternyata tidak berhasil pada kontrak asli, biarkan assertion gagal. Itu hasil yang sah."""


# Petunjuk perbaikan menurut pesan galat. Hanya yang cocok yang dikirim agar token tetap sedikit.
_POC_HINTS = (
    (
        r"incompatible versions",
        "Ada berkas import yang versi Solidity-nya tidak cocok (lihat daftar versi). Biasanya pustaka "
        "token: jangan import pustaka itu, tulis token tiruan sederhana sendiri. Bila yang tidak cocok "
        'kontrak proyek, pakai vm.deployCode("path/Berkas.sol:NamaKontrak", abi.encode(...)).',
    ),
    (
        r"stack too deep",
        "Terlalu banyak variabel lokal. Pindahkan ke variabel state kontrak pengujian atau pecah "
        "testExploit() menjadi beberapa fungsi internal.",
    ),
    (
        r"matching artifact",
        'vm.getCode/deployCode harus memakai "path/Berkas.sol:NamaKontrak" dengan path dari root proyek.',
    ),
    (
        r"placeholder|unlinked|linker",
        "Library ditautkan sendiri oleh Foundry. Cukup `new NamaKontrak(...)`, tanpa creationCode "
        "atau vm.etch.",
    ),
    (
        r"already initialized|initializable|bad_conditions",
        "Kontrak implementasi sudah terkunci. Panggil initialize pada clone-nya:\n"
        "function _clone(address t) internal returns (address r) {\n"
        '  bytes memory k = abi.encodePacked(hex"3d602d80600a3d3981f3363d3d373d3d3d363d73", t, '
        'hex"5af43d82803e903d91602b57fd5bf3");\n'
        "  assembly { r := create(0, add(k, 0x20), mload(k)) }\n}",
    ),
    (
        r"contracts? not allowed|not.{0,12}contract|only eoa|tx\.origin",
        "Fungsi menolak pemanggil berupa kontrak, sedangkan kontrak pengujian adalah kontrak. Pakai "
        "alamat biasa tanpa kode dengan vm.startPrank(attacker, attacker).",
    ),
    (
        r"unrecognized function selector|no fallback",
        "Kontrak tiruan belum memiliki fungsi yang dipanggil kontrak proyek. Cari selector yang gagal "
        "pada jejak lalu lengkapi semua fungsi yang dipakai kode proyek.",
    ),
    (
        r"exceeds balance|insufficient|allowance|: balance",
        "Saldo atau allowance pengirim kurang. vm.prank hanya berlaku untuk SATU panggilan berikutnya; "
        "pastikan setiap transfer dan approve dikirim pemilik token (pakai vm.startPrank).",
    ),
    (
        r"access denied|only |not.?authorized|not the owner|caller is not|privs",
        "Persiapan memerlukan peran. Pada setUp beri peran kepada alamat admin atau kontrak yang "
        "memang memilikinya pada kode proyek, bukan kepada penyerang.",
    ),
    (
        r"arithmetic|underflow|overflow|division",
        "Periksa urutan langkah dan skala angka (desimal, pembulatan, pembagi nol) pada fungsi yang "
        "gagal menurut jejak.",
    ),
    (
        r"BAL#",
        "Kode BAL# berasal dari Balancer. Cocokkan argumen constructor dengan batas pada kontrak, "
        "mis. biaya swap minimum 1e12 dan parameter amplifikasi minimum.",
    ),
)


def poc_hints(message: str) -> str:
    found = [f"- {hint}" for pattern, hint in _POC_HINTS if re.search(pattern, message, re.I)]
    return "\n\nPetunjuk perbaikan:\n" + "\n".join(found) if found else ""


def poc_compile_failed(message: str) -> str:
    return message + poc_hints(message)


def poc_reverted(reason: str, trace: str) -> str:
    detail = f"\nJejak eksekusi:\n{trace}" if trace else ""
    return (
        f"{reason}{detail}{poc_hints(f'{reason} {trace}')}\n\n"
        "PoC berhenti sebelum assertion diperiksa. Bila penyebabnya persiapan (setUp, constructor, "
        "izin, saldo, atau tiruan yang belum lengkap), perbaiki sesuai kode proyek. Bila transaksi "
        "serangan ditolak oleh pengaman kontrak proyek, jangan melemahkan pengaman itu dan jangan "
        "memberi penyerang peran istimewa: uji dengan jumlah lain yang wajar, atau periksa hasilnya "
        "lewat assertion sehingga kegagalan serangan tercatat sebagai assertion yang gagal."
    )


REVIEW_SYSTEM = """Anda pemeriksa independen temuan audit smart contract. Sebuah PoC sudah lolos, tetapi
PoC itu ditulis oleh pihak yang mengajukan temuan, jadi lolosnya PoC BUKAN bukti bahwa temuan benar.
Nilai dari kode proyek, bukan dari komentar atau nama pesan di dalam PoC.

Jawab lima pertanyaan berikut dengan menunjuk baris atau pernyataan kode:
1. jalur: Dapatkah pihak tanpa peran istimewa menjalankan serangan ini pada kontrak yang dipasang
   secara wajar? Perhatikan modifier, msg.sender, dan siapa yang boleh memanggil fungsi.
2. rekayasa: Apakah serangan bergantung pada keadaan yang hanya ada karena PoC membuatnya? Periksa
   siapa msg.sender yang sebenarnya pada PoC, apakah kontrak tiruan menghilangkan perilaku asli
   (mis. rata-rata waktu, pembatasan izin), apakah korban mematikan perlindungan yang tersedia (mis.
   batas minimum diisi 0), dan apakah penyerang tetap untung dengan modal yang masuk akal.
3. dampak: Siapa yang rugi, dan berapa aset atau hak yang berpindah secara tidak sah? Nilai yang
   sekadar berubah, fungsi yang dapat dipanggil orang lain tanpa merugikan, atau penyerang yang
   memakai asetnya sendiri bukan kerugian.
4. rancangan: Apakah perilaku itu memang rancangan kontrak, atau sudah dijaga di tempat lain
   (batas minimum dari pemanggil, pembaruan bunga pada fungsi yang dipanggil, kunci, perantara)?
5. kategori: Apakah akar masalahnya benar berada pada fungsi yang ditunjuk dan sesuai kategorinya?

Pedoman:
- Yang dinilai adalah kode proyek. PoC yang lemah tidak membatalkan celah yang nyata pada kode, dan PoC
  yang membuktikan masalah lain tidak membenarkan temuan ini.
- Fungsi yang memang harus dipanggil dalam transaksi yang sama setelah token dikirim (pola kirim lalu
  panggil, mis. mint/burn/sync pada kolam) bukan celah hanya karena PoC memisahkannya ke dua transaksi.
- Parameter pelindung yang diterima fungsi tetapi tidak pernah diperiksa adalah celah nyata.
- Risiko yang diakui pada komentar tetapi tidak dicegah tetap celah.

Keputusan:
- "tolak" hanya bila Anda dapat menyebut alasan konkret dari kode: serangan tidak dapat dijalankan
  pihak biasa, bergantung pada keadaan rekayasa yang tidak mungkin terjadi di luar PoC, tidak ada
  korban, atau memang rancangan.
- "terima" untuk selain itu, termasuk bila Anda ragu.

Jawab hanya dengan satu blok ```json:
{"jalur": "...", "rekayasa": "...", "dampak": "...", "rancangan": "...", "kategori": "...",
 "keputusan": "terima" atau "tolak", "alasan": "..."}
Lima isian pertama masing-masing paling banyak satu kalimat. `alasan` berisi 2 sampai 4 kalimat Bahasa
Indonesia untuk pengguna yang bukan ahli keamanan: apa yang salah pada kode, apa yang dapat dilakukan
penyerang, dan dampaknya; bila ditolak, jelaskan mengapa bukan kerentanan. Sebut fungsi dalam backtick."""


def review_task(
    category: Category, location: str, function: str, poc_code: str, sources: str
) -> str:
    return f"""Kategori: {category.name}
Arti kategori: {category.summary}
Lokasi: {location} (fungsi {function})

Kode proyek yang relevan:
{sources}

PoC yang lolos:
```solidity
{poc_code}
```"""


FIX_SYSTEM = """Anda memperbaiki kerentanan smart contract yang sudah terbukti oleh PoC.
Perbaikan harus menutup celah sehingga PoC yang sama gagal, tanpa mengubah perilaku normal kontrak
dan tanpa mengubah tanda tangan fungsi publik bila tidak perlu. Kode harus tetap dapat dikompilasi.
Jangan mengubah berkas PoC atau pustaka pihak ketiga.

Jawab hanya dengan satu blok ```json berbentuk:
{"edits": [{"file": "src/Token.sol", "search": "potongan kode asli persis", "replace": "kode pengganti"}]}
`search` harus muncul tepat satu kali pada berkas dan disalin persis termasuk spasi."""


def fix_task(
    suspicion_text: str, poc_code: str, poc_output: str, sources: str, feedback: str | None
) -> str:
    retry = f"\nPercobaan sebelumnya belum berhasil:\n{feedback}\n" if feedback else ""
    return f"""Dugaan yang terbukti:
{suspicion_text}

Kode PoC yang membuktikan kerentanan:
```solidity
{poc_code}
```

Keluaran eksekusi PoC:
{poc_output}
{retry}
Kode proyek yang relevan (sudah memuat perbaikan sebelumnya, bila ada):
{sources}"""


EXPLAIN_SYSTEM = """Anda menulis alasan temuan audit untuk pengguna yang bukan ahli keamanan.
Tulis 2 sampai 4 kalimat dalam Bahasa Indonesia yang mudah dipahami: apa yang salah pada kode,
apa yang dapat dilakukan penyerang, dan dampaknya, berdasarkan dugaan dan hasil PoC.
Sebut nama fungsi dalam backtick. Jangan memakai judul atau daftar."""


def explain_task(suspicion_text: str, poc_output: str) -> str:
    return f"Dugaan agen:\n{suspicion_text}\n\nHasil eksekusi PoC (seluruh assertion lolos):\n{poc_output}"
