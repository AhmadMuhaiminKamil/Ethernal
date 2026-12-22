"""Konfirmasi statis dugaan agen, tanpa LLM, sebelum PoC dibuat.

Kondisi Tabel 3.2 yang semula hanya dijawab agen diperiksa ulang pada kode fungsinya. Dugaan yang
tidak memenuhi salah satu kondisi dibuang sehingga tidak memakan token untuk PoC dan perbaikan.
Pemeriksaan bersifat tekstual pada fungsi itu, modifier yang dipakainya, dan fungsi proyek yang
dipanggilnya, sebab pembacaan harga atau pembaruan bunga sering berada pada fungsi pembantu.
"""

from __future__ import annotations

import re

from .categories import CATEGORIES
from .solidity import ProjectIndex, SolFunction, _match_bracket, mask_comments

_MODIFIER_RE = re.compile(r"\bmodifier\s+(\w+)\s*(\([^)]*\))?[^{;]*\{")
_GUARD = re.compile(r"\b(?:require|assert|if)\s*\(")
_SENDER = re.compile(r"\bmsg\.sender\b|\b_?msgSender\s*\(\s*\)", re.I)
_ALLOWANCE = r"(?:allowance|allowed)\w*"
_AMOUNTS = ("balance", "share", "stake", "fee", "loan", "borrow", "debt", "reward")
_ASSIGN = re.compile(r"(?<![=!<>])(?:[+\-*/])?=(?!=)")
_ARITH = re.compile(
    r"[*/]|\.(?:mul|div|w?r?ad(?:Mul|Div)|mulDiv|scaledMul|scaledDiv)\w*\s*\(|\bmulDiv\w*\s*\(",
    re.I,
)
_MOVE = re.compile(r"\b\w*(?:transfer|mint|burn|withdraw|payout|redeem)\w*\s*\(", re.I)
_RATE = re.compile(r"interest|exchange|rate", re.I)
_UPDATE_CALL = re.compile(
    r"\b\w*(?:accrue|update|refresh|settle|compound|poke|collect)\w*(?:interest|exchange|rate)\w*\s*\(|\baccrue\w*\s*\(",
    re.I,
)
_MARKET = re.compile(
    r"getReserves|reserve|balanceOf|totalSupply|exchangeRate|getPrice|getRate|calcValue"
    r"|getLiquidity|calcLiquidity|\w*price\w*|\bbalance\s*\(",
    re.I,
)
_CALL = re.compile(r"\b([A-Za-z_]\w*)\s*\(")
CALL_DEPTH = 2  # tingkat pemanggilan fungsi yang ikut dibaca
_LOWER_BOUND = re.compile(r"min|limit|slip|desire", re.I)


def _modifiers(index: ProjectIndex) -> dict[str, str]:
    found: dict[str, str] = {}
    for source in index.sources.values():
        text = mask_comments(source)
        for match in _MODIFIER_RE.finditer(text):
            end = _match_bracket(text, match.end() - 1, "{", "}")
            if end != -1:
                found.setdefault(match.group(1), text[match.end() : end])
    return found


def full_body(fn: SolFunction, modifiers: dict[str, str]) -> str:
    """Isi fungsi setelah modifier disisipkan: kode sebelum `_;` mendahului isi fungsi."""
    before, after = [], []
    for name in fn.modifiers:
        head, _, tail = modifiers.get(name, "").partition("_;")
        before.append(head)
        after.insert(0, tail)
    return "\n".join([*before, mask_comments(fn.body)[1:-1], *after])


def _callable_bodies(index: ProjectIndex) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for fn in index.functions:
        body = mask_comments(fn.body)[1:-1] if fn.body.strip().startswith("{") else ""
        if body.strip() and body not in found.setdefault(fn.name, []):
            found[fn.name].append(body)
    return found


def follow_calls(
    code: str, bodies: dict[str, list[str]], path: frozenset[str], depth: int = CALL_DEPTH
) -> str:
    """Menyisipkan isi fungsi yang dipanggil sebelum pernyataan pemanggilnya, sesuai urutan jalannya.

    Pemanggilan dikenali dari nama, jadi fungsi bernama sama pada kontrak lain ikut disisipkan.
    """
    if not depth:
        return code
    parts, start = [], 0
    for match in _CALL.finditer(code):
        name = match.group(1)
        if name in path or not bodies.get(name):
            continue
        cut = max(start, max(code.rfind(c, 0, match.start()) for c in ";{}") + 1)
        parts.append(code[start:cut])
        for body in bodies[name]:
            parts.append(f"\n{follow_calls(body, bodies, path | {name}, depth - 1)};\n")
        start = cut
    return "".join(parts) + code[start:]


def statements(code: str) -> list[str]:
    """Pernyataan berurutan. Titik koma di dalam kurung (kepala for) tidak memisahkan."""
    parts, depth, current = [], 0, ""
    for ch in code:
        depth += (ch == "(") - (ch == ")")
        if ch in ";{}" and depth <= 0:
            parts.append(" ".join(current.split()))
            current, depth = "", 0
        else:
            current += ch
    parts.append(" ".join(current.split()))
    return [p for p in parts if p]


def guards(code: str) -> list[str]:
    """Isi kurung setiap require, assert, dan if."""
    out = []
    for match in _GUARD.finditer(code):
        end = _match_bracket(code, match.end() - 1, "(", ")")
        if end != -1:
            out.append(code[match.end() : end])
    return out


def _split_assignment(statement: str) -> tuple[str, str] | None:
    match = _ASSIGN.search(statement)
    if not match or _GUARD.match(statement) or statement.startswith(("for ", "for(", "while")):
        return None
    return statement[: match.start()], statement[match.end() :]


def _is_local(left: str) -> bool:
    """Deklarasi variabel lokal, mis. `uint256 x` atau `(uint a, uint b)`."""
    words = re.sub(r"\[[^\]]*\]|\b(?:memory|storage|calldata)\b", " ", left).strip()
    return bool(re.match(r"^\(?\s*[\w.]+\s+\w+", words))


def _distributes(statement: str) -> bool:
    """Menghitung, menetapkan, atau menyalurkan saldo, share, stake, biaya, pinjaman, imbalan."""
    if _GUARD.match(statement) or not any(w in statement.lower() for w in _AMOUNTS):
        return False
    if _MOVE.search(statement):
        return True
    pair = _split_assignment(statement)
    return pair is not None and (not _is_local(pair[0]) or bool(_ARITH.search(pair[1])))


def _updates_rate(statement: str) -> bool:
    if _UPDATE_CALL.search(statement):
        return True
    pair = _split_assignment(statement)
    return pair is not None and not _is_local(pair[0]) and bool(_RATE.search(pair[0]))


def _updates_checkpoint(statement: str) -> bool:
    if re.search(r"\b\w*checkpoint\w*\s*\(", statement, re.I):
        return not _GUARD.match(statement)
    pair = _split_assignment(statement)
    return pair is not None and not _is_local(pair[0]) and "checkpoint" in pair[0].lower()


def _wrong_order(code: str, updates) -> bool:
    items = statements(code)
    update = next((i for i, s in enumerate(items) if updates(s)), None)
    value = next((i for i, s in enumerate(items) if _distributes(s) and not updates(s)), None)
    return update is not None and value is not None and value < update


def _approval(fn: SolFunction, code: str) -> bool:
    if re.search(r"safeApprove|delete\s+[^;]*approv", code, re.I):
        return False
    if re.search(rf"{_ALLOWANCE}[^;]*(?:[<>]=?|=(?!=))", code, re.I):
        return False
    return any(re.search(r"approv|allowance|allowed", g, re.I) for g in guards(code))


def _first_deposit(fn: SolFunction, code: str) -> bool:
    name = r"[\w.]*(?:total|supply|liquidity|share)\w*(?:\([^()]*\)|\[[^\]]*\])*(?:\.\w+(?:\(\))?)*"
    zero = re.search(rf"{name}\s*==\s*0\b|\b0\s*==\s*{name}", code, re.I)
    equal = re.search(r"=\s*[A-Za-z_][\w.]*\s*;|==\s*0\s*\)?\s*\?\s*[A-Za-z_]\w*\s*:", code)
    return bool(zero) and bool(equal or re.search(r"\b\w*mint\s*\(", code, re.I))


def _tainted(code: str, source: re.Pattern[str]):
    """Pernyataan yang memuat sumber, langsung atau lewat variabel lokal yang berasal darinya."""
    names: set[str] = set()
    for statement in statements(code):
        pair = _split_assignment(statement)
        right = pair[1] if pair else statement
        words = set(re.findall(r"\w+", right))
        if source.search(right) or words & names:
            if pair:
                names.update(re.findall(r"(\w+)\s*(?:,|\)|$)", pair[0].strip()))
            yield statement, pair


def _price(fn: SolFunction, code: str) -> bool:
    return any(_ARITH.search(p[1] if p else s) for s, p in _tainted(code, _MARKET))


def _vote(fn: SolFunction, code: str) -> bool:
    return any(p and "vote" in p[0].lower() for _, p in _tainted(code, re.compile("weight", re.I)))


def _front_running(fn: SolFunction, code: str) -> bool:
    if any("only" in name.lower() for name in fn.modifiers):
        return False
    if re.search(r"transferFrom\s*\(\s*(?:msg\.sender|_?msgSender)", code, re.I):
        return False
    return not any(
        _SENDER.search(g) or re.search("lock(?!\\.|s?Number|s?timestamp)", g, re.I)
        for g in guards(code)
    )


def _slippage(fn: SolFunction, code: str) -> bool:
    banned = (
        "Uniswap Pancake CurveFi stableSwap3Pool stableSwapPool ROUTER.addLiquidity pool.add_liquidity "
        "ROUTER.removeLiquidity swapExactTokensForTokens addLiquidity() removeLiquidity()"
    )
    if any(word.lower() in code.lower() for word in banned.split()):
        return False
    sides = re.findall(r"([\w.]+)\s*[<>]=?\s*([\w.]+)", code)
    return not any(_LOWER_BOUND.search(word) for side in sides for word in side)


def _unauthorized(fn: SolFunction, code: str) -> bool:
    if re.search(
        r"safeTransfer|\btransfer\s*\(\s*(?:msg\.sender|_?msgSender)|verifyEIP712|(?:validate|verify)\w*Sign"
        rf"|{_ALLOWANCE}[^;]*(?:\.sub\s*\(|-=)",
        code,
        re.I,
    ):
        return False
    if any(
        _SENDER.search(g) or re.search(r"allowance|allowed|approv", g, re.I) for g in guards(code)
    ):
        return False
    errors = r"transfer amount exceeds allowance|TRANSFER_AMOUNT_EXCEEDS_ALLOWANCE|allowance\[_sender\]|allowances\[sender\]"
    return not all(
        re.search(p, code) for p in (r"_transfer\(", r"_approve\(", errors, "return true")
    )


_CHECKS = {
    1: _approval,
    2: _first_deposit,
    3: _price,
    4: lambda fn, code: True,
    5: _vote,
    6: _front_running,
    7: lambda fn, code: _wrong_order(code, _updates_rate),
    8: lambda fn, code: _wrong_order(code, _updates_checkpoint),
    9: _slippage,
    10: _unauthorized,
}


class StaticFilter:
    def __init__(self, index: ProjectIndex) -> None:
        self.index = index
        self.modifiers = _modifiers(index)
        self.bodies = _callable_bodies(index)

    def confirms(self, category: int, file: str, line: int) -> bool:
        """True bila seluruh kondisi Tabel 3.2 dipenuhi kode fungsi pada lokasi tersebut."""
        fn = self.index.function_at(file, line)
        if fn is None:
            return True
        rule = next(c for c in CATEGORIES if c.number == category)
        if not rule.scenario_filter(fn):
            return False
        code = follow_calls(full_body(fn, self.modifiers), self.bodies, frozenset({fn.name}))
        return _CHECKS[category](fn, code)


def poc_uses_project(code: str) -> bool:
    """PoC memuat kode proyek, bukan hanya kontrak tiruan dan pustaka."""
    paths = re.findall(r"\bimport\b[^;]*?[\"']([^\"']+)[\"']", mask_comments(code))
    own = [
        p for p in paths if not re.match(r"(?:forge-std|ds-test|@|openzeppelin|solmate)", p, re.I)
    ]
    return bool(own) or bool(re.search(r"\b(?:deployCode|getCode)\s*\(", code))
