"""Tahap 5, penyusunan laporan. Format sama dengan web/src/features/audit/report/build-report-markdown.ts."""

from __future__ import annotations

import re

from .schemas import Finding

FIX_STATUS_LABEL = {"fixed": "Diperbaiki", "fix-failed": "Perbaikan belum berhasil"}


def slugify(text: str) -> str:
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", text.lower()))


def project_slug(project_name: str) -> str:
    """Nama proyek untuk nama berkas/folder: `Token Uji!` -> `token-uji`, kosong -> `proyek`."""
    return slugify(project_name) or "proyek"


def count_fixed(findings: list[Finding]) -> int:
    return sum(1 for finding in findings if finding.fix_status == "fixed")


def _render_finding(finding: Finding) -> str:
    return "\n".join(
        [
            f"### #{finding.number} {finding.category}",
            "",
            f"- Kategori: {finding.category}",
            f"- Lokasi: `{finding.file}:{finding.line}`",
            f"- Status perbaikan: {FIX_STATUS_LABEL[finding.fix_status]}",
            "",
            f"Alasan: {finding.reason}",
            "",
            "#### Kode PoC",
            "",
            "```solidity",
            finding.poc_code,
            "```",
            "",
            "#### Perubahan kode",
            "",
            "```diff",
            finding.patch,
            "```",
        ]
    )


def build_report_markdown(project_name: str, findings: list[Finding]) -> str:
    header = [
        f"# Laporan audit Ethernal: {project_name}",
        "",
        "## Ringkasan",
        "",
        f"- Kerentanan ditemukan: {len(findings)}",
        f"- Sudah diperbaiki: {count_fixed(findings)}",
        "",
        "## Temuan",
        "",
    ]
    body = (
        "\n\n".join(_render_finding(f) for f in findings)
        if findings
        else "Tidak ada kerentanan yang terbukti pada sepuluh kategori yang diperiksa."
    )
    return "\n".join(header) + "\n" + body + "\n"


def report_filename(project_name: str) -> str:
    return f"laporan-{project_slug(project_name)}.md"


def fixed_code_filename(project_name: str) -> str:
    return f"kode-diperbaiki-{project_slug(project_name)}.zip"
