#!/usr/bin/env python3
"""按 dictx 的规则生成本地口令。

默认模式不需要关键词。常规模式会套到脚本自带的 admin、test、root 这些词上。
传入 --keyword 或 --username 后，再按同样的规则追加。
"""

from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "dicts" / "password" / "local" / "dictx" / "all.txt"
SURNAMES = ROOT / "dicts" / "password" / "local" / "passmaker" / "seed" / "Chinese_last_name_top100.txt"

WEAK_NUM = [
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10",
    "00", "11", "22", "33", "44", "55", "66", "77", "88", "99", "100",
    "000", "111", "222", "333", "444", "555", "666", "777", "888", "999", "1000",
    "0000", "1111", "2222", "3333", "4444", "5555", "6666", "7777", "8888", "9999",
    "10000", "00000", "11111", "22222", "33333", "44444", "55555", "66666", "77777",
    "88888", "99999", "100000",
    "000000", "111111", "222222", "333333", "444444", "555555", "666666", "777777",
    "888888", "999999",
    "12", "123", "1234", "12345", "123456", "12345678", "1001", "5211314", "01234",
    "123123", "456123", "654321", "9876543210", "987654321", "123456789",
    "112233", "520", "1314",
]

NUM_SUFFIX = [
    "123", "1234", "1314", "12345", "123456", "123456.", "1234567", "123456789",
    "456789", "88", "888", "8888", "999999", "666", "111", "000",
]

WEAK_YEAR = [str(year) for year in range(2007, 2027)]

WEAK_STR = ["a", "aa", "aaa", "ab", "abc", "!@#", "!@#456", "qq.com"]

WEAK_PASS = [
    "admin", "test", "guest", "root", "pass", "NULL", "druid", "user", "ces",
    "ceshi", "tomcat", "sys", "system",
]

STRONG_PASSWD = [
    "admin123", "admin@123", "admin.123", "admin#123", "admin888", "Admin888s.",
    "admin12345", "admin111", "adminadmin", "admintest", "administrator",
    "Admin@123", "admin@1234", "Admin@1234",
    "root123", "root@123", "ceshi123", "ceshi@123", "test123", "test@123", "Test@123",
    "1qaz!@#$", "123qaz", "!QAZ2wsx", "1qaz!QAZ", "1qaz2wsx", "1qaz@WSX", "1!qaz2@wsx",
    "QAZwsx123", "!QAZ3edc", "1qaz@WSX#EDC", "!QAZ@WSX#EDC", "1qaz2wsx3edc",
    "1234@Qaz#123", "1q2w3e4r", "1234qwer", "!q2w3e4r", "2wsx#EDC", "2wsx@WSX",
    "QWER!@#$", "#EDC4rfv", "qweasd", "qwert123", "qwe123", "qwe123456",
    "12345qwe", "1234QWER", "1234abcd", "123456ab", "abc!@#12",
    "pass123", "pass@123", "password", "p@ssword", "passw0rd",
    "Pa$$w0rd", "P@ssw0rd", "P@$$word", "P@$$word123", "Passwd@123", "Passwd12",
    "Passwd@123456", "P@ssw0rd!", "P2ssw0rd",
    "aa123456", "AAss1122", "Aa123456", "123456Aa", "aaaAAA123", "a1b2c3d4",
    "Abc123!", "Abc123!@#", "abc123", "abc123!", "abc1234!", "@bcd1234", "abc123!@#",
    "abcd1234", "Abcd1234", "abcABC123", "abcd123456789", "123123ABC",
]

COMPOUND_SURNAMES = [
    "ouyang", "taishi", "shangguan", "situ", "sima", "zhuge", "xiahou",
    "dongfang", "huangfu", "gongsun", "linghu", "zhongli", "yuwen",
    "zhangsun", "helian", "nalan", "dugu", "yuchi", "moqi", "weichi", "tantai",
]

DICT1 = WEAK_NUM + NUM_SUFFIX + WEAK_YEAR + WEAK_STR
DEFAULT_DICT = WEAK_NUM + NUM_SUFFIX + WEAK_YEAR + WEAK_STR + WEAK_PASS + STRONG_PASSWD


def add(rows: list[str], value: str) -> None:
    if value:
        rows.append(value)


def regular(keyword: str) -> list[str]:
    rows = [keyword]
    rows.extend(DEFAULT_DICT)
    for word in WEAK_PASS:
        for suffix in NUM_SUFFIX:
            add(rows, word + suffix)
    for item in DICT1:
        add(rows, keyword + item)
        add(rows, item + keyword)
        add(rows, keyword.capitalize() + item)
        add(rows, item.capitalize() + keyword)
        add(rows, keyword + "@" + item)
        add(rows, item + "@" + keyword)
        add(rows, keyword.capitalize() + "@" + item)
        add(rows, item.capitalize() + "@" + keyword)
        add(rows, keyword.upper() + "@" + item)
        add(rows, keyword.upper() + "@" + item.upper())
        add(rows, keyword + "." + item)
        add(rows, keyword + "#" + item)
        add(rows, keyword.capitalize() + item + ".")
        add(rows, keyword.capitalize() + item + "#")
    return rows


def load_surnames() -> list[str]:
    names = list(COMPOUND_SURNAMES)
    if SURNAMES.exists():
        names.extend(line.strip().lower() for line in SURNAMES.read_text(encoding="utf-8").splitlines())
    names = [name for name in names if name]
    return sorted(set(names), key=len, reverse=True)


def name_forms(username: str, surnames: list[str]) -> list[str]:
    name = username.strip()
    lower = name.lower()
    parts: list[str] = []
    for surname in surnames:
        if lower.startswith(surname) and len(lower) > len(surname):
            parts = [surname, lower[len(surname):]]
            break
    if len(parts) >= 2:
        given = "".join(parts[1:])
        initials = "".join(part[0] for part in parts)
        forms = [
            "".join(parts),
            parts[0].capitalize() + given,
            parts[0].upper() + given,
            "".join(part.upper() for part in parts),
            initials,
            parts[0] + "".join(part[0] for part in parts[1:]),
            parts[0][0].upper() + "".join(part[0] for part in parts[1:]),
            "".join(part[0].upper() for part in parts),
        ]
    else:
        forms = [lower, lower.capitalize(), lower.upper()]
    seen: set[str] = set()
    unique: list[str] = []
    for form in forms:
        if form and form not in seen:
            seen.add(form)
            unique.append(form)
    return unique


def single_user(username: str, surnames: list[str]) -> list[str]:
    rows: list[str] = []
    for form in name_forms(username, surnames):
        rows.append(form)
        for suffix in NUM_SUFFIX:
            add(rows, form + suffix)
        rows.extend(regular(form))
    rows.extend(DEFAULT_DICT)
    return rows


def dedupe(rows: list[str]) -> list[str]:
    seen: set[str] = set()
    unique: list[str] = []
    for row in rows:
        if row not in seen:
            seen.add(row)
            unique.append(row)
    return unique


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 dictx 风格的本地口令")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--keyword", action="append", default=[], help="企业简称或域名关键词，可重复")
    parser.add_argument("--username", action="append", default=[], help="拼音用户名，可重复")
    args = parser.parse_args()

    rows: list[str] = []
    rows.extend(DEFAULT_DICT)
    for word in WEAK_PASS:
        rows.extend(regular(word))
    surnames = load_surnames()
    for keyword in args.keyword:
        keyword = keyword.strip()
        if keyword:
            rows.extend(regular(keyword))
    for username in args.username:
        if username.strip():
            rows.extend(single_user(username, surnames))

    final = dedupe(rows)
    final.sort(key=lambda item: (len(item), item))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(f"{row}\n" for row in final), encoding="utf-8")
    print(f"{args.out}: {len(final)} lines, {args.out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
