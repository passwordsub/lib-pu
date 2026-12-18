#!/usr/bin/env python3
"""按 zombie 的 weakpass 规则生成本地口令。

规则文件是 hashcat 风格：原词、大小写，以及在末尾追加数字和符号。
默认套在 admin、root、password 这些通用词上，并写入内置弱口令表。
"""

from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "dicts" / "password" / "local" / "zombie"
DEFAULT_RULE = BASE / "weakpass.rule"
DEFAULT_OUT = BASE / "all.txt"

BASE_WORDS = ["admin", "root", "password", "pass", "test", "guest", "user", "adm"]

COMMON_PWD = [
    "123456", "admin", "admin123", "root", "password", "123", "1",
    "admin@123", "Admin@123", "P@ssw0rd", "Passw0rd", "12345678",
    "test", "test123", "123qwe!@#", "123456789", "000000", "1234567890",
    "8888888", "!QAZ2wsx", "1qaz2wsx", "1QAZ2wsx", "1qaz@WSX",
    "sysadmin", "system", "1qaz!QAZ", "2wsx@WSX", "qwe123!@#",
    "admin@huawei.com",
]

TOP10_PWD = [
    "admin", "admin1", "123456", "12345", "adm", "000000", "111111",
    "root", "administrator", "guest",
]

TOP100_PWD = [
    "password", "password1", "passw0rd", "p@ssw0rd", "admin", "admin1",
    "administartor", "admin123", "admin111", "admin12345", "admin123456",
    "admin888", "adm888", "Admin", "Admin1", "Admin@123", "admin@123",
    "adm", "super", "123456", "123456789", "guest", "0", "000", "000000",
    "1qaz@WSX3edc", "1qazxsw2", "zmalqp", "1qaz@WSX", "qwerty", "12345678",
    "11111111", "1111111", "111111", "11111", "1111", "111", "1", "12345",
    "123123", "1234567", "1234", "1234567890", "555555", "666666", "123321",
    "654321", "7777777", "123", "777777", "987654321", "121212", "abc123",
    "112233", "159753", "1q2w3e4r", "54321", "pass@123", "222222",
    "qwertyuiop", "qwerty123", "vip", "asdasd", "123qwe", "123654",
    "iloveyou", "a1b2c3", "999999", "1q2w3e", "usr", "333333", "123123123",
    "1qaz2wsx", "gfhjkm", "159357", "abcd1234", "131313", "789456",
    "aaaaaa", "zxcvbnm", "asdfghjkl", "1234qwer", "88888888", "987654",
    "888888", "qwe123", "asdfgh", "master", "12345678910", "1237895",
    "1234561", "12344321", "444444", "789456123", "qwer1234", "123456789a",
    "q1w2e3r4",
]

SERVICE_PWD = [
    "ftp", "www", "mysql", "sa", "postgre", "postgresql", "mongo", "redis",
    "rsync", "oracle", "manager", "change_on_install",
]


def apply_rule(word: str, rule: str) -> str | None:
    if rule == ":":
        return word
    value = word
    for token in rule.split():
        if token == "c":
            value = value[:1].upper() + value[1:].lower()
        elif token == "u":
            value = value.upper()
        elif token == "C":
            value = value[:1].lower() + value[1:].upper()
        elif token.startswith("$") and len(token) == 2:
            value += token[1]
        else:
            return None
    return value


def load_rules(path: Path) -> list[str]:
    rules: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if not text or text.startswith("#"):
            continue
        rules.append(text)
    return rules


def extra_year_rules() -> list[str]:
    """weakpass.rule 的四位年份停在 2022，这里按同样的写法补到 2026。"""
    rules: list[str] = []
    for year in range(2023, 2027):
        digits = " ".join(f"${digit}" for digit in str(year))
        for prefix in ("", "c "):
            rules.append(f"{prefix}{digits}")
            rules.append(f"{prefix}{digits} $!")
            rules.append(f"{prefix}$! {digits}")
            rules.append(f"{prefix}{digits} $! $@ $#")
    return rules


def generate(rules: list[str], words: list[str]) -> list[str]:
    rows: list[str] = []
    rows.extend(COMMON_PWD)
    rows.extend(TOP10_PWD)
    rows.extend(TOP100_PWD)
    rows.extend(SERVICE_PWD)
    for word in words:
        for rule in rules:
            made = apply_rule(word, rule)
            if made:
                rows.append(made)
    seen: set[str] = set()
    unique: list[str] = []
    for row in rows:
        if row and row not in seen:
            seen.add(row)
            unique.append(row)
    unique.sort(key=lambda item: (len(item), item))
    return unique


def main() -> None:
    parser = argparse.ArgumentParser(description="按 zombie weakpass 规则生成本地口令")
    parser.add_argument("--rule", type=Path, default=DEFAULT_RULE)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--word", action="append", default=[], help="额外基础词，可重复")
    args = parser.parse_args()

    words = list(BASE_WORDS)
    for word in args.word:
        cleaned = word.strip()
        if cleaned and cleaned not in words:
            words.append(cleaned)
    rows = generate(load_rules(args.rule) + extra_year_rules(), words)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(f"{row}\n" for row in rows), encoding="utf-8")
    print(f"{args.out}: {len(rows)} lines, {args.out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
