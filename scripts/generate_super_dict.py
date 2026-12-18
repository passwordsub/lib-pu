#!/usr/bin/env python3
"""按 super-password-dict 说明里的规则生成本地口令。

不填姓名、公司、域名时，只生成通用弱口令。
填了之后，姓名的各种拼写会和弱口令、域名、域名前缀、公司全拼、公司简拼全部组合。
"""

from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "dicts" / "password" / "local" / "super-password-dict"

WEAK_NUM = [
    "1",
    "2",
    "12",
    "11",
    "22",
    "000",
    "0000",
    "000000",
    "123",
    "1234",
    "123456",
    "123123",
    "111",
    "1111",
    "111111",
    "888",
    "8888",
    "888888",
    "520",
    "1314",
    "1999",
    "2000",
    "2016",
    "2018",
    "2019",
    "2020",
    "2021",
    "2022",
    "2023",
    "2024",
    "2025",
    "2026",
]

WEAK_STRING = [
    "abc",
    "Abc",
    "ABC",
    "Aa",
    "abcd",
    "Abcd",
    "admin",
    "Admin",
    "pass",
    "Pass",
    "passwd",
    "Passwd",
    "password",
    "Password",
    "user",
    "test",
    "guest",
    "love",
    "super",
]

KEYBOARD = [
    "AaBbCc",
    "Abc123!@#",
    "@bcd1234",
    "abc123!@#",
    "abcABC123",
    "ABCabc123",
    "1qaz!@#$",
    "QAZwsx123",
    "Pa$$w0rd",
    "P@ssw0rd",
    "P@$$word",
    "P@$$word123",
    "!QAZ2wsx",
    "!QAZ3edc",
    "2wsx#EDC",
    "1!qaz2@wsx",
    "1q2w3e4r",
    "1234abcd",
    "1234qwer",
    "1qaz!QAZ",
    "1qaz2wsx",
    "1qaz@WSX",
    "1qaz@WSX#EDC",
    "!q2w3e4r",
    "1234QWER",
    "QWER!@#$",
    "p@ssw0rd",
    "#EDC4rfv",
]

TAILS = ("", "!", ".", "#")
MARKS = ("@", "#")


def dedupe(rows: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for row in rows:
        if row and row not in seen:
            seen.add(row)
            out.append(row)
    return out


def weak_cores() -> list[str]:
    cores: list[str] = []
    cores.extend(WEAK_NUM)
    cores.extend(WEAK_STRING)
    for word in WEAK_STRING:
        for num in WEAK_NUM:
            cores.append(word + num)
            for mark in MARKS:
                cores.append(f"{word}{mark}{num}")
    cores.extend(KEYBOARD)
    return dedupe(cores)


def base_weak(cores: list[str]) -> list[str]:
    rows: list[str] = []
    for num in WEAK_NUM:
        if len(num) >= 6:
            rows.append(num)
    for word in WEAK_STRING:
        if len(word) >= 6:
            rows.append(word)
    for word in WEAK_STRING:
        for num in WEAK_NUM:
            for mark in MARKS:
                rows.append(f"{word}{mark}{num}")
    for core in cores:
        for tail in TAILS:
            value = core + tail
            if len(value) >= 6:
                rows.append(value)
    rows.extend(KEYBOARD)
    return dedupe(rows)


def with_tails(value: str) -> list[str]:
    return [value + tail for tail in TAILS]


def attach_weak(stem: str, cores: list[str]) -> list[str]:
    rows: list[str] = []
    for core in cores:
        rows.extend(with_tails(stem + core))
        for mark in MARKS:
            rows.append(f"{stem}{mark}{core}")
    return rows


def join_pair(left: str, right: str, cores: list[str], *, direct_weak: bool) -> list[str]:
    rows = with_tails(left + right)
    for mark in MARKS:
        rows.extend(with_tails(f"{left}{mark}{right}"))
        rows.extend(with_tails(f"{right}{mark}{left}"))
    for core in cores:
        for tail in TAILS:
            if direct_weak:
                rows.append(f"{left}{right}{core}{tail}")
            for mark in MARKS:
                rows.append(f"{left}{mark}{right}{core}{tail}")
                rows.append(f"{right}{mark}{left}{core}{tail}")
    return rows


def name_forms(xing: str, given: str, given_capital: str, given_initial: str) -> list[str]:
    forms: list[str] = []
    given_full = given or given_capital
    given_lower = given_full.lower() if given_full else ""
    initial_forms = []
    if given_initial:
        initial_forms.extend([given_initial.lower(), given_initial.upper()])
    if xing and given_lower:
        forms.append(xing.lower() + given_lower)
        forms.append(xing + given_full)
        if given_capital:
            forms.append(xing + given_capital)
        forms.append(xing[0].upper() + given_lower)
        forms.append(xing[0].lower() + given_lower)
    if xing and initial_forms:
        for initial in initial_forms:
            forms.append(xing + initial)
            forms.append(xing.lower() + initial)
    return dedupe(forms)


def split_names(xing: str, given: str, given_capital: str, given_initial: str) -> list[str]:
    """姓和名中间带 @/# 的形式，再交给弱口令规则。"""
    rows: list[str] = []
    given_full = (given or given_capital).lower() if (given or given_capital) else ""
    initials = []
    if given_initial:
        initials.extend([given_initial.lower(), given_initial.upper()])
    if xing and initials:
        for surname in (xing, xing.lower()):
            for initial in initials:
                for mark in MARKS:
                    rows.append(f"{surname}{mark}{initial}")
    if xing and given_full:
        for surname in (xing[0].upper(), xing[0].lower()):
            for mark in MARKS:
                rows.append(f"{surname}{mark}{given_full}")
    return dedupe(rows)


def org_values(domain: str, company: str, short: str) -> list[tuple[str, bool]]:
    values: list[tuple[str, bool]] = []
    if domain:
        values.append((domain, False))
        prefix = domain.split(".", 1)[0]
        if prefix and prefix != domain:
            values.append((prefix, True))
    if company:
        values.append((company.lower(), True))
    if short:
        for form in (short, short.lower(), short.upper()):
            values.append((form, True))
    merged: dict[str, bool] = {}
    for value, direct_weak in values:
        merged[value] = merged.get(value, False) or direct_weak
    return list(merged.items())


def generate(args: argparse.Namespace) -> tuple[list[str], list[str]]:
    cores = weak_cores()
    base = base_weak(cores)
    rows = list(base)

    if args.chinese:
        rows.extend(attach_weak(args.chinese, cores))

    forms = name_forms(args.xing, args.given, args.given_capital, args.given_initial)
    if args.alias:
        forms.append(args.alias.lower())
        forms = dedupe(forms)
    forms.extend(split_names(args.xing, args.given, args.given_capital, args.given_initial))

    orgs = org_values(args.domain, args.company, args.company_short)
    for form in forms:
        if len(form) >= 6:
            rows.append(form)
        rows.extend(attach_weak(form, cores))
        for org, direct_weak in orgs:
            rows.extend(join_pair(form, org, cores, direct_weak=direct_weak))

    for org, _direct_weak in orgs:
        if len(org) >= 6:
            rows.append(org)
        rows.extend(attach_weak(org, cores))
        for mark in MARKS:
            for core in cores:
                rows.append(f"{org}{mark}{core}")

    return base, dedupe(rows)


def write(path: Path, rows: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{row}\n" for row in rows), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="生成本地超级口令字典")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--chinese", default="", help="中文姓名")
    parser.add_argument("--alias", default="", help="花名")
    parser.add_argument("--xing", default="", help="姓的拼音，首字母大写，如 Wang")
    parser.add_argument("--given", default="", help="名的驼峰或全拼，如 XiaoMing")
    parser.add_argument("--given-capital", default="", help="名首字母大写，如 Xiaoming")
    parser.add_argument("--given-initial", default="", help="名的首字母，如 xm")
    parser.add_argument("--company", default="", help="公司全拼")
    parser.add_argument("--company-short", default="", help="公司简拼")
    parser.add_argument("--domain", default="", help="主域名")
    args = parser.parse_args()

    base, final = generate(args)
    write(args.out / "base-weak.txt", base)
    write(args.out / "all.txt", final)
    print(f"{args.out / 'base-weak.txt'}: {len(base)} lines")
    print(f"{args.out / 'all.txt'}: {len(final)} lines")


if __name__ == "__main__":
    main()
