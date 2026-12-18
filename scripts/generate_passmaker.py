#!/usr/bin/env python3
"""按 passmaker 的种子和规则生成本地口令。

不传 --domain / --topic 时，用键盘、数字、年份、符号、中文姓、英文姓做全排列。
传入之后，再额外生成域名和主题的组合。不使用上游配置里的示例域名。
"""

from __future__ import annotations

import argparse
import itertools
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "dicts" / "password" / "local" / "passmaker"
SEED = BASE / "seed"
DICT = BASE / "dict"

SPECIAL = list("!@#$%^&*()_~.")
LEET = {
    "a": "4",
    "i": "1",
    "e": "3",
    "t": "7",
    "o": "0",
    "s": "5",
    "g": "9",
    "z": "2",
}


def load(path: Path) -> list[str]:
    rows: list[str] = []
    seen: set[str] = set()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        item = line.strip()
        if item and item not in seen:
            seen.add(item)
            rows.append(item)
    return rows


def extend_years(full: list[str], short: list[str]) -> tuple[list[str], list[str]]:
    full_set = set(full)
    short_set = set(short)
    for year in range(1979, 2027):
        full_set.add(str(year))
        short_set.add(f"{year % 100:02d}")
    return sorted(full_set), sorted(short_set)


def case_forms(words: list[str]) -> list[str]:
    rows: list[str] = []
    seen: set[str] = set()
    for word in words:
        for form in (word, word.lower(), word.capitalize()):
            if form not in seen:
                seen.add(form)
                rows.append(form)
    return rows


def leet_forms(words: list[str]) -> list[str]:
    rows: list[str] = []
    seen: set[str] = set()
    for word in words:
        lower = word.lower()
        for src, dst in LEET.items():
            if src in lower:
                changed = lower.replace(src, dst)
                if changed not in seen:
                    seen.add(changed)
                    rows.append(changed)
    return rows


def write_lines(handle, rows: list[str]) -> int:
    for row in rows:
        handle.write(row + "\n")
    return len(rows)


def write_products(handle, groups: list[list[str]]) -> int:
    count = 0
    for ordered in itertools.permutations(groups):
        for combo in itertools.product(*ordered):
            handle.write("".join(combo) + "\n")
            count += 1
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 passmaker 风格的本地口令")
    parser.add_argument("--out", type=Path, default=BASE / "all.txt")
    parser.add_argument("--domain", action="append", default=[], help="域名或公司拼音，可重复")
    parser.add_argument("--topic", action="append", default=[], help="主题词，可重复")
    args = parser.parse_args()

    year, year2 = extend_years(load(SEED / "4_years.txt"), load(SEED / "2_years.txt"))
    keyboard = case_forms(load(SEED / "4_keyboard_walk.txt") + load(SEED / "common_keyboard_walk.txt"))
    number = load(SEED / "common_number.txt")
    chinese = case_forms(load(SEED / "Chinese_last_name_top100.txt"))
    english = case_forms(load(SEED / "english_name.txt"))
    special = SPECIAL

    extras: list[str] = []
    for name in (
        "weak_pass_chinese.txt",
        "weak_pass_top100.txt",
        "weak_pass_keyboard_walk.txt",
        "english_name_with_chinese_last_name.txt",
    ):
        extras.extend(load(DICT / name))
    extras.extend(keyboard)
    extras.extend(number)
    extras.extend(year)
    extras.extend(chinese)
    extras.extend(english)
    extras.extend(leet_forms(chinese))
    extras.extend(leet_forms(english))
    extras.extend(leet_forms(keyboard))

    pairs = [
        (keyboard, year),
        (keyboard, year2),
        (keyboard, number),
        (keyboard, special),
        (number, year),
        (number, year2),
        (number, special),
        (year, special),
        (year2, special),
        (chinese, year),
        (chinese, year2),
        (chinese, number),
        (chinese, keyboard),
        (chinese, special),
        (english, year),
        (english, year2),
        (english, number),
        (english, special),
        (english, keyboard),
        (chinese, english),
    ]
    triples = [
        (keyboard, special, year),
        (keyboard, special, number),
        (number, special, year),
        (chinese, special, year),
        (chinese, special, number),
        (chinese, special, keyboard),
        (english, special, year),
        (english, special, number),
    ]
    for label in args.domain + args.topic:
        forms = case_forms([label.strip()])
        pairs.extend(
            [
                (forms, year),
                (forms, year2),
                (forms, number),
                (forms, keyboard),
                (forms, special),
                (forms, chinese),
                (forms, english),
            ]
        )
        triples.extend(
            [
                (forms, special, year),
                (forms, special, year2),
                (forms, special, keyboard),
                (forms, special, number),
            ]
        )

    raw = args.out.with_suffix(".raw.txt")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    with raw.open("w", encoding="utf-8") as handle:
        total += write_lines(handle, extras)
        for groups in pairs:
            total += write_products(handle, list(groups))
        for groups in triples:
            total += write_products(handle, list(groups))
    print(f"raw {total} lines")
    subprocess.run(
        ["sort", "-u", "-o", str(args.out), str(raw)],
        check=True,
        env={"LC_ALL": "C", "PATH": "/usr/bin:/bin"},
    )
    raw.unlink()
    lines = sum(1 for _ in args.out.open("rb"))
    print(f"{args.out}: {lines} lines, {args.out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
