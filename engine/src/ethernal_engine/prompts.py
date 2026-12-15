"""Teks perintah untuk LLM. Seluruh keputusan akhir tetap ditentukan hasil eksekusi Foundry."""

from __future__ import annotations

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
PoC dijalankan SATU kali pada simulasi EVM lokal; hasil eksekusi pertama menjadi penentu, jadi
tulis kode yang pasti dapat dikompilasi dan dijalankan.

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
    category: Category, suspicion_text: str, contract_name: str, sources: str, project_info: str
) -> str:
    return f"""Nama kontrak pengujian: {contract_name}
Kategori: {category.name}
Tujuan yang harus dibuktikan assertion: {category.poc_goal}

Dugaan agen:
{suspicion_text}

Informasi proyek:
{project_info}

Kode proyek yang relevan:
{sources}"""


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
