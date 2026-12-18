#!/usr/bin/env python3
"""按 dicttools 的三列规则生成本地口令。

界面把选中的字段放进最多三列，再按列顺序拼接，默认只保留长度 7 到 12 的结果。
不传姓名、手机、证件、公司、域名时，只用界面里自带的常用词、连接符和年份。
"""

from __future__ import annotations

import argparse
import itertools
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "dicts" / "password" / "local" / "dicttools" / "all.txt"

PHRASES = [
    "!@#",
    "456",
    "lost",
    "1234",
    "QAZ",
    "wsx",
    "qwer",
    "edc",
    "qazwsx",
    "dding",
    "company",
    "china",
    "1.",
]

LINKS = list("!@#$%^&*()_+~=-")


def case_forms(words: list[str]) -> list[str]:
    rows: list[str] = []
    seen: set[str] = set()
    for word in words:
        forms = [word]
        if any(char.isalpha() for char in word):
            forms.extend((word.lower(), word.upper(), word.capitalize()))
        for form in forms:
            if form and form not in seen:
                seen.add(form)
                rows.append(form)
    return rows


def years() -> list[str]:
    return [str(year) for year in range(1996, 2027)]


def split_values(values: list[str]) -> list[str]:
    rows: list[str] = []
    seen: set[str] = set()
    for value in values:
        for part in value.split(","):
            item = part.strip()
            if item and item not in seen:
                seen.add(item)
                rows.append(item)
    return rows


def generate(fields: list[list[str]], min_len: int, max_len: int) -> list[str]:
    seen: set[str] = set()
    rows: list[str] = []
    for width in (1, 2, 3):
        for chosen in itertools.product(fields, repeat=width):
            for combo in itertools.product(*chosen):
                word = "".join(combo)
                if min_len <= len(word) <= max_len and word not in seen:
                    seen.add(word)
                    rows.append(word)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 dicttools 风格的本地口令")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--min-len", type=int, default=7)
    parser.add_argument("--max-len", type=int, default=12)
    parser.add_argument("--surname", action="append", default=[])
    parser.add_argument("--given", action="append", default=[])
    parser.add_argument("--birthday", action="append", default=[])
    parser.add_argument("--phone", action="append", default=[])
    parser.add_argument("--qq", action="append", default=[])
    parser.add_argument("--id-suffix", action="append", default=[])
    parser.add_argument("--spouse", action="append", default=[])
    parser.add_argument("--child", action="append", default=[])
    parser.add_argument("--company", action="append", default=[])
    parser.add_argument("--work-id", action="append", default=[])
    parser.add_argument("--domain", action="append", default=[])
    parser.add_argument("--system", action="append", default=[])
    parser.add_argument("--old-account", action="append", default=[])
    args = parser.parse_args()

    fields = [
        case_forms(PHRASES),
        LINKS,
        years(),
    ]
    for raw in (
        args.surname,
        args.given,
        args.birthday,
        args.phone,
        args.qq,
        args.id_suffix,
        args.spouse,
        args.child,
        args.company,
        args.work_id,
        args.domain,
        args.system,
        args.old_account,
    ):
        values = split_values(raw)
        if values:
            fields.append(case_forms(values))

    rows = generate(fields, args.min_len, args.max_len)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(f"{row}\n" for row in rows), encoding="utf-8")
    print(f"{args.out}: {len(rows)} lines, {args.out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
