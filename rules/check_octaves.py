#!/usr/bin/env python3
"""Проверка канона октав.

Что делает:
1. Сверяет octaves.json с формулой f_n = f0 * phi^(n-1).
2. Проверяет, что таблица в CLAUDE_OCTAVES_BUDANOV.md содержит те же значения.
3. Ищет в живых документах запрещённые якоря (7,83 Гц, резонанс Шумана) и падает.

Исторические документы не проверяются по умолчанию: их не переписывают задним
числом. Для отчёта по ним есть --scan с путями, он печатает предупреждения.

Код возврата: 0 если канон цел и живые документы чистые, 1 иначе.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import List, Tuple

RULES = Path(__file__).resolve().parent
CANON = RULES / "CLAUDE_OCTAVES_BUDANOV.md"
DATA = RULES / "octaves.json"
LIVE_DOCS = [
    RULES.parent / "SOUL.md",
    Path.home() / "ГЛАВНАЯ ПАПКА" / "SOUL.md",
]
FORBIDDEN = (
    re.compile(r"7[.,]83[^\d]{0,12}(?:Гц|Hz|герц)", re.IGNORECASE),
    re.compile(r"резонанс[а-я]*\s+Шумана", re.IGNORECASE),
    re.compile(r"частот[а-я]*\s+Земли", re.IGNORECASE),
)


def load_data() -> dict:
    with DATA.open(encoding="utf-8") as handle:
        return json.load(handle)


def check_numbers(data: dict) -> List[str]:
    errors = []
    phi = (1 + math.sqrt(5)) / 2
    if abs(data["phi"] - phi) > 1e-12:
        errors.append(f"phi: {data['phi']} != {phi}")
    if len(data["octaves"]) != 8:
        errors.append(f"ожидалось 8 октав, найдено {len(data['octaves'])}")
    for row in data["octaves"]:
        expected = data["f0_hz"] * phi ** (row["octave"] - 1)
        if abs(row["freq_hz"] - expected) > 1e-6:
            errors.append(
                f"октава {row['octave']}: {row['freq_hz']} != {expected:.6f}")
        if row.get("phi_power") not in (None, row["octave"] - 1):
            errors.append(f"октава {row['octave']}: phi_power не сходится")
    return errors


def check_canon_table(data: dict) -> List[str]:
    errors = []
    text = CANON.read_text(encoding="utf-8")
    for row in data["octaves"]:
        value = f"{row['freq_hz']:.3f}"
        if value not in text:
            errors.append(f"в таблице канона нет значения {value} (октава {row['octave']})")
    if "7,83" in text and "История" not in text:
        errors.append("в каноне упомянута база 7,83 без пометки об отмене")
    return errors


def scan_forbidden(paths: List[Path]) -> List[Tuple[Path, int, str]]:
    hits = []
    for path in paths:
        if not path.exists() or not path.is_file():
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8",
                                                     errors="replace").splitlines(), 1):
            for pattern in FORBIDDEN:
                if pattern.search(line):
                    hits.append((path, lineno, line.strip()[:120]))
                    break
    return hits


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scan", nargs="*", type=Path,
                        help="дополнительные документы для отчёта, не для падения")
    args = parser.parse_args(argv)

    data = load_data()
    errors = check_numbers(data) + check_canon_table(data)

    live_hits = scan_forbidden(LIVE_DOCS)
    for path, lineno, line in live_hits:
        errors.append(f"{path}:{lineno}: запрещённый якорь: {line}")

    for path, lineno, line in scan_forbidden(args.scan or []):
        print(f"предупреждение (историческое): {path}:{lineno}: {line}")

    if errors:
        print("канон нарушен:")
        for item in errors:
            print(" -", item)
        return 1

    values = ", ".join(f"{r['freq_hz']:.3f}" for r in data["octaves"])
    print(f"канон октав v{data['version']} в порядке: {values} Гц")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
