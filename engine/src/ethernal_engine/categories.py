"""Sepuluh kategori kerentanan logika bisnis (Tabel 3.1 dan 3.2), aturan dari GPTScan.

Setiap kategori memuat:
- `scenario_filter`: kondisi 1 pada Tabel 3.2 (nama, isi, visibilitas, dan parameter fungsi),
  dijalankan oleh alat `cari_fungsi_kandidat` milik agen;
- `conditions`: seluruh kondisi Tabel 3.2 yang diperiksa agen secara berurutan;
- `poc_goal`: kondisi yang harus dibuktikan assertion PoC (kriteria lolos pengujian, 3.2.3).
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from .solidity import SolFunction, mask_comments


def _body(fn: SolFunction) -> str:
    return mask_comments(fn.body)


def _has_any(text: str, words: list[str], *, case: bool = False) -> bool:
    if case:
        return any(word in text for word in words)
    lowered = text.lower()
    return any(word.lower() in lowered for word in words)


def _is_public(fn: SolFunction) -> bool:
    return fn.visibility in {"public", "external"}


def _has_address_param(fn: SolFunction) -> bool:
    return re.search(r"\baddress\b", fn.params) is not None


SWAP_FUNCTIONS = [
    "swapExactTokensForTokens",
    "swapTokensForExactTokens",
    "swapExactETHForTokens",
    "swapETHForExactTokens",
    "swapExactTokensForETH",
    "swapTokensForExactETH",
]


@dataclass(frozen=True)
class Category:
    number: int
    name: str
    summary: str
    scenario: str
    scenario_filter: Callable[[SolFunction], bool]
    conditions: tuple[str, ...]
    poc_goal: str


CATEGORIES: tuple[Category, ...] = (
    Category(
        1,
        "Approval Not Cleared",
        "Allowance ditambahkan atau diperiksa sebelum transfer token, tetapi tidak dihapus "
        "setelah transfer selesai.",
        "Fungsi yang isinya memuat kata approval atau approved sekaligus memuat kata transfer.",
        lambda fn: (
            _has_any(_body(fn), ["approval", "approved"]) and _has_any(_body(fn), ["transfer"])
        ),
        (
            "Apakah ada fungsi yang isinya memuat kata approval atau approved sekaligus memuat kata transfer?",
            "Apakah fungsi tersebut tidak memakai safeApprove, tidak menghapus izin dengan perintah delete, "
            "tidak membandingkan allowance dengan jumlah transfer, dan tidak menetapkan ulang nilai allowance?",
            "Apakah ada pernyataan require, if, atau assert yang menambahkan atau memeriksa izin sebelum transfer?",
        ),
        "Setelah transfer pertama selesai, nilai allowance tidak berkurang atau tidak dihapus, dan "
        "spender dapat memakai izin yang sama untuk memindahkan token kembali.",
    ),
    Category(
        2,
        "Risky First Deposit",
        "Setoran atau mint share pada pool, dan total share ditetapkan sama dengan setoran pertama "
        "saat supply nol.",
        "Fungsi yang isinya memuat kata total atau tokenSupply sekaligus memuat kata supply, "
        "liquidity, atau tokenSupply.",
        lambda fn: (
            _has_any(_body(fn), ["total", "tokenSupply"])
            and _has_any(_body(fn), ["supply", "liquidity", "tokenSupply"])
        ),
        (
            "Apakah ada fungsi yang isinya memuat kata total atau tokenSupply sekaligus memuat kata "
            "supply, liquidity, atau tokenSupply?",
            "Apakah variabel atau function total pasokan dibandingkan dengan nol melalui operator ==?",
            "Apakah variabel total share yang dicetak ditetapkan sama dengan jumlah setoran, atau jumlah "
            "setoran dipakai sebagai argumen pemanggilan function yang namanya berakhiran mint?",
        ),
        "Dimulai dari kolam kosong, penyerang yang menyetor pertama dengan jumlah sangat kecil lalu "
        "mengirim token langsung ke kontrak dapat membuat penyetor berikutnya menerima share nol atau "
        "lebih kecil dari seharusnya, sehingga penyerang dapat menarik token lebih banyak daripada "
        "yang disetorkannya.",
    ),
    Category(
        3,
        "Price Manipulation by AMM",
        "Nilai atau harga liquidity pool token dihitung dari reserve atau saldo yang dapat dimanipulasi.",
        "Fungsi yang namanya memuat calculateLoss, addLiquidity, getLiquidity, atau calcLiquidity, "
        "atau yang isinya memuat getPrice, getRate, addLiquidity, getLiquidity, calcLiquidity, "
        "calcValue, exchangeRate, totalSupply, balanceOf, atau getReserves.",
        lambda fn: (
            _has_any(fn.name, ["calculateLoss", "addLiquidity", "getLiquidity", "calcLiquidity"])
            or _has_any(
                _body(fn),
                [
                    "getPrice",
                    "getRate",
                    "addLiquidity",
                    "getLiquidity",
                    "calcLiquidity",
                    "calcValue",
                    "exchangeRate",
                    "totalSupply",
                    "balanceOf",
                    "getReserves",
                ],
            )
        ),
        (
            "Apakah ada fungsi yang namanya memuat calculateLoss, addLiquidity, getLiquidity, atau "
            "calcLiquidity, atau yang isinya memuat getPrice, getRate, addLiquidity, getLiquidity, "
            "calcLiquidity, calcValue, exchangeRate, totalSupply, balanceOf, atau getReserves?",
            "Apakah variabel yang menyimpan nilai atau harga token likuiditas bergantung pada variabel "
            "atau function yang menyimpan cadangan pasar, harga AMM, kurs, atau perhitungan saldo, "
            "pasokan, dan jumlah likuiditas token?",
        ),
        "Harga yang dibaca kontrak berubah setelah penyerang mengubah cadangan atau saldo kolam, "
        "misalnya dengan swap dalam jumlah besar, dan saldo akhir penyerang lebih besar daripada "
        "saldo awalnya.",
    ),
    Category(
        4,
        "Price Manipulation by Buying Tokens",
        "Pembelian token melalui antarmuka Uniswap atau PancakeSwap yang dapat memengaruhi harga.",
        "Fungsi yang namanya memuat buy dan isinya memanggil salah satu dari enam function swap "
        "pada router Uniswap V2.",
        lambda fn: _has_any(fn.name, ["buy"]) and _has_any(_body(fn), SWAP_FUNCTIONS, case=True),
        (
            "Apakah ada fungsi yang namanya memuat buy dan isinya memanggil salah satu dari enam "
            "function swap pada router Uniswap V2?",
            "Apakah nama token yang dibeli, yang ditunjukkan agen, terdapat pada kode fungsi tersebut?",
        ),
        "Penyerang dapat memicu pembelian tersebut di antara transaksinya sendiri, sehingga harga "
        "token berubah setelah pembelian dan saldo akhir penyerang lebih besar daripada saldo awalnya.",
    ),
    Category(
        5,
        "Vote Manipulation by Flashloan",
        "Jumlah suara dihitung dari bobot suara yang dapat dimanipulasi dengan flash loan.",
        "Fungsi yang isinya memuat kata Vote sekaligus kata Weight.",
        lambda fn: _has_any(_body(fn), ["vote"]) and _has_any(_body(fn), ["weight"]),
        (
            "Apakah ada fungsi yang isinya memuat kata Vote sekaligus memuat kata Weight?",
            "Apakah jumlah suara dihitung dari variabel atau pemanggilan function yang menyimpan bobot suara?",
        ),
        "Penyerang yang meminjam token dalam jumlah besar, memberikan suara, lalu mengembalikan "
        "token tersebut dalam satu transaksi memperoleh jumlah suara yang lebih besar daripada token "
        "yang dimilikinya sebelum meminjam.",
    ),
    Category(
        6,
        "Front Running",
        "Mint atau collect token yang ditetapkan ke penerima tanpa pemeriksaan pengirim, sehingga "
        "dapat didahului transaksi lain.",
        "Fungsi yang namanya memuat mint, vest, atau collect, bersifat public atau external, dan "
        "memiliki parameter bertipe address.",
        lambda fn: (
            _has_any(fn.name, ["mint", "vest", "collect"])
            and _is_public(fn)
            and _has_address_param(fn)
        ),
        (
            "Apakah ada fungsi yang namanya memuat mint, vest, atau collect, bersifat public atau "
            "external, dan memiliki parameter bertipe address?",
            "Apakah fungsi tersebut tidak memanggil transferFrom dengan msg.sender sebagai alamat asal, "
            "tidak memiliki pernyataan if atau require yang memeriksa msg.sender, tidak memiliki "
            "pernyataan if, require, atau assert yang memeriksa status kunci (lock), dan tidak memiliki "
            "pengubah (modifier) yang namanya memuat only?",
            "Apakah fungsi tidak memanggil safeTransferFrom, atau alamat asal pada pemanggilan "
            "safeTransferFrom berasal dari parameter fungsi dan bukan msg.sender?",
        ),
        "Setelah korban menyiapkan kondisinya, penyerang dapat memanggil fungsi tersebut lebih dulu "
        "dengan alamat penerima miliknya, sehingga token atau imbalan yang seharusnya diterima korban "
        "berpindah ke penyerang.",
    ),
    Category(
        7,
        "Wrong Interest Rate Order",
        "Pembaruan interest rate atau exchange rate dilakukan dalam urutan yang keliru terhadap "
        "perhitungan saldo atau reward.",
        "Fungsi yang isinya memuat kata interest, exchange, atau rate.",
        lambda fn: _has_any(_body(fn), ["interest", "exchange", "rate"]),
        (
            "Apakah ada fungsi yang isinya memuat kata interest, exchange, atau rate?",
            "Apakah agen menemukan dua pernyataan yang berbeda, yaitu pernyataan pertama yang "
            "memperbarui bunga atau nilai tukar dan pernyataan pertama yang menghitung, menetapkan, atau "
            "menyalurkan saldo, share, stake, biaya, pinjaman, atau imbalan?",
            "Apakah pernyataan yang menghitung, menetapkan, atau menyalurkan tersebut dijalankan lebih "
            "dulu daripada pernyataan yang memperbarui bunga atau nilai tukar?",
        ),
        "Dengan memajukan waktu agar bunga bertambah, nilai yang diterima atau dibayar penyerang "
        "dihitung dengan bunga yang belum diperbarui, sehingga penyerang memperoleh keuntungan atau "
        "protokol menanggung kerugian dibandingkan perhitungan dengan bunga terbaru.",
    ),
    Category(
        8,
        "Wrong Checkpoint Order",
        "Pencatatan checkpoint pengguna dilakukan dalam urutan yang keliru terhadap perhitungan "
        "saldo atau reward.",
        "Fungsi yang isinya memuat kata checkpoint.",
        lambda fn: _has_any(_body(fn), ["checkpoint"]),
        (
            "Apakah ada fungsi yang isinya memuat kata checkpoint?",
            "Apakah agen menemukan dua pernyataan yang berbeda, yaitu pernyataan pertama yang memanggil "
            "checkpoint dan pernyataan pertama yang menghitung, menetapkan, atau menyalurkan saldo, "
            "share, stake, biaya, pinjaman, atau imbalan?",
            "Apakah pernyataan yang menghitung, menetapkan, atau menyalurkan tersebut dijalankan lebih "
            "dulu daripada pemanggilan checkpoint?",
        ),
        "Penyerang yang baru menerima token dapat mengklaim imbalan untuk periode sebelum token "
        "tersebut dimilikinya, sehingga imbalan yang diterima lebih besar daripada yang seharusnya.",
    ),
    Category(
        9,
        "Slippage",
        "Swap atau penambahan likuiditas tanpa batas minimum hasil, sehingga rentan terhadap "
        "serangan sandwich.",
        "Fungsi yang isinya memuat calculateSwap, calSwap, calculateLiquidity, calLiquidity, "
        "addLiquidity, removeLiquidity, atau slipLimit.",
        lambda fn: _has_any(
            _body(fn),
            [
                "calculateSwap",
                "calSwap",
                "calculateLiquidity",
                "calLiquidity",
                "addLiquidity",
                "removeLiquidity",
                "slipLimit",
            ],
            case=True,
        ),
        (
            "Apakah ada fungsi yang isinya memuat calculateSwap, calSwap, calculateLiquidity, "
            "calLiquidity, addLiquidity, removeLiquidity, atau slipLimit?",
            "Apakah fungsi tersebut tidak memuat Uniswap, Pancake, CurveFi, stableSwap3Pool, "
            "stableSwapPool, ROUTER.addLiquidity, pool.add_liquidity, ROUTER.removeLiquidity, "
            "swapExactTokensForTokens, addLiquidity(), maupun removeLiquidity()?",
            "Apakah tidak ada variabel batas minimum yang dibandingkan melalui operator <, <=, >, "
            "atau >= pada fungsi tersebut?",
        ),
        "Dengan swap penyerang sebelum dan sesudah transaksi korban, transaksi korban tetap berhasil "
        "meskipun korban menerima hasil lebih sedikit daripada tanpa serangan, dan penyerang "
        "memperoleh keuntungan.",
    ),
    Category(
        10,
        "Unauthorized Transfer",
        "Token dipindahkan dari alamat yang berbeda dari pengirim tanpa pemeriksaan allowance.",
        "Fungsi yang bersifat public atau external, namanya memuat transfer atau burn, dan isinya "
        "memanggil transfer.",
        lambda fn: (
            _is_public(fn)
            and _has_any(fn.name, ["transfer", "burn"])
            and re.search(r"transfer\w*\s*\(", _body(fn), re.IGNORECASE) is not None
        ),
        (
            "Apakah ada fungsi yang bersifat public atau external, namanya memuat transfer atau burn, "
            "dan isinya memanggil transfer?",
            "Apakah fungsi tersebut tidak memanggil safeTransfer, tidak memanggil transfer dengan "
            "msg.sender sebagai alamat tujuan, tidak memverifikasi tanda tangan (verifyEIP712 atau "
            "validate/verify...Sign), tidak memeriksa msg.sender atau allowance melalui require, if, "
            "atau assert, tidak mengurangi allowance setelah dipakai, dan tidak memuat sekaligus "
            "pemanggilan _transfer dan _approve, pesan kesalahan allowance terlampaui (allowance[_sender], "
            "allowances[sender], 'transfer amount exceeds allowance', atau "
            "TRANSFER_AMOUNT_EXCEEDS_ALLOWANCE), serta return true?",
            "Apakah variabel yang menyimpan alamat pengirim transfer tidak dibandingkan dengan "
            "msg.sender melalui operator == atau !=?",
        ),
        "Penyerang dapat memindahkan token milik korban yang tidak pernah memberikan izin, sehingga "
        "saldo korban berkurang dan saldo penyerang bertambah.",
    ),
)

CATEGORY_COUNT = len(CATEGORIES)


def candidates(category: Category, functions: list[SolFunction]) -> list[SolFunction]:
    """Fungsi yang memenuhi kondisi 1 (skenario) suatu kategori. Fungsi interface dilewati."""
    return [
        fn for fn in functions if fn.contract_kind != "interface" and category.scenario_filter(fn)
    ]
