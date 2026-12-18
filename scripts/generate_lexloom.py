#!/usr/bin/env python3
"""按 LexLoom 的口令规则生成本地字典。

只生成常见弱口令、键盘组合，以及季节、月份、星期和年份的组合。
不填姓名、生日、公司或其他个人资料。
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "dicts" / "password" / "local" / "lexloom" / "all.txt"

SPECIAL_TAILS = ["!", "@", "#", "$", "~", ".", "*", "!!", "!@", "!#", "@@", "##", "!@#"]
NUM_SUFFIXES = [
    "1", "12", "123", "1234", "12345", "123456", "12345678", "123456789",
    "0", "00", "01", "11", "111", "222", "333", "666", "777", "888", "999",
    "0000", "1111", "6666", "8888", "9999", "110", "911", "123123", "112233",
    "123321", "007", "404",
]
SEASONS = ["spring", "summer", "autumn", "fall", "winter"]
MONTHS = [
    "january", "february", "march", "april", "may", "june", "july", "august",
    "september", "october", "november", "december",
    "jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec",
]
WEEKDAYS = [
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday",
    "mon", "tue", "wed", "thu", "fri", "sat", "sun",
]
KEYBOARD = [
    "qwerty", "qwertyuiop", "asdfgh", "asdfghjkl", "zxcvbn", "zxcvbnm",
    "1qaz2wsx", "qazwsx", "qazwsxedc", "1234qwer", "qwer1234",
    "!@#$%", "!@#$%^&*", "passwd", "password", "passw0rd", "p@ssw0rd",
]
COMMON = [
    "password", "password123", "admin", "admin123", "admin888", "admin!@#",
    "administrator", "root", "root123", "test", "test123", "guest",
    "default", "changeme", "welcome", "login", "master",
    "123456", "12345678", "111111", "000000", "888888",
    "iloveyou", "monkey", "dragon", "shadow", "superman", "batman",
    "Aa123456", "Aa123456!", "P@ssw0rd", "P@ssw0rd!", "Qwer1234!",
]


def case_variants(word: str) -> set[str]:
    lowered = word.strip().lower()
    if not lowered:
        return set()
    return {lowered, lowered.capitalize(), lowered.upper()}


def year_variants(today: datetime | None = None) -> list[str]:
    year = (today or datetime.now()).year
    years: set[str] = set()
    for value in range(year - 3, year + 2):
        years.update((str(value), str(value)[-2:]))
    return sorted(years)


def temporal(words: list[str], years: list[str], pool: set[str]) -> None:
    variants: set[str] = set()
    for word in words:
        variants.update(case_variants(word))
    pool.update(variants)
    tails = [""] + SPECIAL_TAILS
    for word in variants:
        for year in years:
            for tail in tails:
                pool.add(f"{word}{year}{tail}")
                pool.add(f"{word}_{year}{tail}")
        for number in NUM_SUFFIXES[:5]:
            for tail in tails[:3]:
                pool.add(f"{word}{number}{tail}")


def generate(min_len: int = 6, max_len: int = 24) -> list[str]:
    pool: set[str] = set()
    years = year_variants()
    temporal(SEASONS, years, pool)
    temporal(MONTHS, years, pool)
    temporal(WEEKDAYS, years, pool)
    for pattern in KEYBOARD:
        pool.update(case_variants(pattern))
        pool.add(pattern + "123")
        pool.add(pattern + "!")
    pool.update(COMMON)
    kept = [item for item in pool if item and min_len <= len(item) <= max_len]
    return sorted(kept, key=lambda item: (len(item), item))


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 LexLoom 风格的口令")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--min", type=int, default=6, dest="min_len")
    parser.add_argument("--max", type=int, default=24, dest="max_len")
    args = parser.parse_args()
    rows = generate(args.min_len, args.max_len)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(f"{row}\n" for row in rows), encoding="utf-8")
    print(f"{args.out}: {len(rows)} lines, {args.out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
