#!/usr/bin/env python3
"""按 dictionary-generator 的弱口令表生成本地口令。

只取通用弱口令、年份组合，以及 MySQL、SSH、Web、FTP 的默认口令。
不生成字符集穷举，也不收用户名和 IP。
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "dicts" / "password" / "local" / "dictionary-generator" / "all.txt"

COMMON_WEAK_PASSWORDS = [
    "123456", "12345678", "123456789", "111111", "000000", "666666", "888888",
    "abcdef", "abcdefg", "qwerty", "qwertyuiop", "asdfgh", "zxcvbn",
    "password", "password123", "admin123", "admin888", "123abc",
    "admin", "administrator", "root", "guest", "user", "test",
    "default", "123", "1234", "12345", "54321", "pass", "passwd",
    "cisco", "huawei", "router", "switch", "network", "firewall",
    "cisco123", "huawei123", "changeme", "toor", "setup",
    "admin123456", "admin@123", "Admin@123", "P@ssw0rd", "P@55w0rd",
    "welcome", "welcome123", "abc123", "Password1", "Password01",
    "passw0rd", "pa55word", "iloveyou", "sunshine",
    "admin2023", "admin2024", "2023", "2024", "qwerty123",
    "admin#123", "admin_123", "admin.123", "admin-123",
    "admin!@#", "P@ssword",
    "!QAZ@WSX", "Qwerty123!", "1qaz2wsx", "Aa123456", "Aa12345678",
    "admin@2023", "admin@2024", "Admin@2023", "Admin@2024",
]

SERVICE_WEAK_PASSWORDS = {
    "mysql": [
        "root", "mysql", "admin", "password", "123456",
        "root123", "mysql123", "Admin123", "admin123", "root@123",
        "toor", "mysql@123", "db123", "qwerty", "password123",
    ],
    "ssh": [
        "root", "admin", "user", "password", "123456", "admin123",
        "root123", "toor", "raspberry", "ubuntu", "kali", "alpine",
        "password123", "qwerty", "test", "user123", "admin@123",
    ],
    "web": [
        "admin", "admin123", "administrator", "webadmin", "root",
        "user", "guest", "password", "123456", "Admin@123",
        "webmaster", "test", "demo", "manager", "weblogic",
        "tomcat", "jenkins", "Password1", "P@ssw0rd",
    ],
    "ftp": [
        "anonymous", "admin", "ftp", "user", "ftpuser",
        "admin123", "root", "pass", "password", "123456",
        "ftpadmin", "test", "upload", "download", "ftp@123",
    ],
}

YEAR_BASES = ["admin", "root", "password", "pass", "qwerty", "abc", "test", "user"]
YEAR_SEPARATORS = ["@", "#", "_", ".", "-", "!"]


def year_passwords(today: datetime | None = None) -> list[str]:
    current = (today or datetime.now()).year
    years = range(current - 5, current + 3)
    rows: list[str] = []
    for base in YEAR_BASES:
        for year in years:
            rows.append(f"{base}{year}")
            for sep in YEAR_SEPARATORS:
                rows.append(f"{base}{sep}{year}")
                rows.append(f"{base.capitalize()}{sep}{year}")
    return rows


def generate() -> list[str]:
    rows = list(COMMON_WEAK_PASSWORDS)
    rows.extend(year_passwords())
    for passwords in SERVICE_WEAK_PASSWORDS.values():
        rows.extend(passwords)
    seen: set[str] = set()
    unique: list[str] = []
    for row in rows:
        if row and row not in seen:
            seen.add(row)
            unique.append(row)
    unique.sort(key=lambda item: (len(item), item))
    return unique


def main() -> None:
    parser = argparse.ArgumentParser(description="生成 dictionary-generator 的弱口令")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    rows = generate()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("".join(f"{row}\n" for row in rows), encoding="utf-8")
    print(f"{args.out}: {len(rows)} lines, {args.out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
