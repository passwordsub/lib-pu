#!/usr/bin/env python3
"""把 dicts/password 里的口令文本去重，再写成不超过 100MB 的分片。

来源目录保持原样。结果写到 dicts/compiled/part-001.txt 起。
许可证、脚本和规则不读。压缩包里的文本词表会展开。
账户:密码、账户/密码会再抽出密码。csv、xlsx、json 和设备默认口令说明里的密码也收。
"""

from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "dicts" / "password"
OUTPUT = ROOT / "dicts" / "compiled"
CACHE = ROOT / ".cache" / "consolidate"
MAX_BYTES = 100 * 1024 * 1024

TEXT_SUFFIXES = {".txt", ".text", ".dict", ".dic", ".csv"}
SKIP_SUFFIXES = {
    ".dll",
    ".exe",
    ".gif",
    ".jpg",
    ".jpeg",
    ".ocx",
    ".png",
    ".py",
    ".rule",
    ".sh",
    ".xls",
}
ARCHIVE_SUFFIXES = {".7z", ".gz", ".rar", ".tgz", ".zip"}
SKIP_NAMES = {
    "license",
    "license.txt",
    "licence",
    "licence.txt",
    "readme",
    "readme.md",
    "readme.txt",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="去重并按 100MB 重写口令")
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--max-mb", type=int, default=100)
    return parser.parse_args()


def want(path: Path) -> bool:
    name = path.name.lower()
    if name in SKIP_NAMES or name.startswith("."):
        return False
    suffix = path.suffix.lower()
    if suffix in SKIP_SUFFIXES:
        return False
    if suffix in ARCHIVE_SUFFIXES or suffix in {".xlsx", ".json", ".md"}:
        return True
    return suffix in TEXT_SUFFIXES or suffix == ""


PLACEHOLDERS = {
    "<blank>",
    "<n/a>",
    "<empty>",
    "(none)",
    "(empty)",
    "n/a",
    "none",
    "blank",
    "null",
}
HASH_RE = re.compile(r"^(?:[0-9a-fA-F]{32}|[0-9a-fA-F]{40}|[0-9a-fA-F]{64}|[0-9a-fA-F]{128})$")
ACCOUNT_RE = re.compile(r"[A-Za-z][A-Za-z0-9._@-]{0,31}")
SHEET_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
SHEET_T = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"


def keep_text(item: str) -> bool:
    return bool(item) and len(item) <= 4096


def pair_password(item: str) -> str | None:
    """从 账户:密码 或 账户/密码 里取出密码。哈希和网址不拆。"""
    sep = None
    if item.count(":") == 1 and "：" not in item:
        sep = ":"
    elif item.count("：") == 1 and ":" not in item:
        sep = "："
    if sep is not None:
        left, right = (part.strip() for part in item.split(sep, 1))
        if not left or not right or right.startswith("//"):
            return None
        if left.lower() in {"http", "https", "ftp"}:
            return None
        if len(left) > 128 or len(right) > 256:
            return None
        if right.lower() in PLACEHOLDERS or HASH_RE.match(right):
            return None
        if right.startswith(("$1$", "$2a$", "$2b$", "$2y$", "$5$", "$6$", "{SHA}")):
            return None
        return right
    if item.count("/") != 1 or ":" in item or "：" in item or any(ch.isspace() for ch in item):
        return None
    left, right = (part.strip() for part in item.split("/", 1))
    if not ACCOUNT_RE.fullmatch(left or ""):
        return None
    if not right or len(right) > 128 or any(ch.isspace() for ch in right):
        return None
    if right.lower() in PLACEHOLDERS or HASH_RE.match(right) or right.startswith("//"):
        return None
    return right


def password_header(cell: str) -> bool:
    text = cell.strip().lower().replace(" ", "")
    if not text:
        return False
    if ("用户名" in text or "username" in text or "帐号" in text or "账号" in text) and not any(
        key in text for key in ("密码", "口令", "password", "passwd")
    ):
        return False
    return any(key in text for key in ("密码", "口令", "password", "passwd"))


def field_passwords(value: str) -> list[str]:
    found: list[str] = []
    for part in re.split(r"[\n,;；、]+", value):
        item = part.strip().strip('"').strip()
        if not item or item.lower() in PLACEHOLDERS:
            continue
        if item.lower().startswith(("http://", "https://")):
            continue
        secret = pair_password(item)
        if secret:
            found.append(secret)
            continue
        if len(item) <= 128 and not any(ch.isspace() for ch in item):
            found.append(item)
    return found


def iter_lines(raw: bytes):
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw.decode("utf-16")
        for line in text.splitlines():
            item = line.strip().lstrip("\ufeff")
            if keep_text(item):
                yield item, False
                secret = pair_password(item)
                if secret and secret != item and keep_text(secret):
                    yield secret, True
        return
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    for line in raw.splitlines():
        line = line.strip()
        if not line or b"\x00" in line:
            continue
        item = decode_line(line).strip()
        if not keep_text(item):
            continue
        yield item, False
        secret = pair_password(item)
        if secret and secret != item and keep_text(secret):
            yield secret, True


def high_gbk_pairs(line: bytes) -> bool:
    index = 0
    pairs = 0
    while index < len(line):
        byte = line[index]
        if byte < 0x80:
            index += 1
            continue
        if index + 1 >= len(line) or line[index + 1] < 0x80:
            return False
        pairs += 1
        index += 2
    return pairs > 0


def decode_line(line: bytes) -> str:
    try:
        return line.decode("utf-8")
    except UnicodeError:
        pass
    if high_gbk_pairs(line):
        try:
            return line.decode("gbk")
        except UnicodeError:
            pass
    return line.decode("latin-1")


def decode_text(raw: bytes) -> str | None:
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    try:
        return raw.decode("utf-8")
    except UnicodeError:
        pass
    if high_gbk_pairs(raw):
        try:
            return raw.decode("gbk")
        except UnicodeError:
            pass
    return raw.decode("latin-1")


def iter_wordlist(raw: bytes, withcount: bool = False):
    for item, extracted in iter_lines(raw):
        if withcount and not extracted:
            parts = item.split()
            if len(parts) >= 2 and parts[0].isdigit():
                secret = " ".join(parts[1:]).strip()
                if keep_text(secret):
                    yield secret, True
                continue
        yield item, extracted


def member_wanted(name: str) -> bool:
    base = Path(name).name.lower()
    if not base or base.startswith(".") or base in SKIP_NAMES:
        return False
    suffix = Path(base).suffix.lower()
    if suffix in SKIP_SUFFIXES:
        return False
    return suffix in TEXT_SUFFIXES or suffix == ""


def seven_members(path: Path):
    dest = CACHE / "unpack"
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    if path.suffix.lower() == ".rar":
        command = ["bsdtar", "-xf", str(path), "-C", str(dest)]
    else:
        executable = shutil.which("7z") or "/opt/homebrew/bin/7z"
        command = [executable, "x", f"-o{dest}", "-y", str(path)]
    try:
        subprocess.run(command, check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        print(f"skip archive {path.name}: {exc}", flush=True)
        shutil.rmtree(dest, ignore_errors=True)
        return
    try:
        for file in sorted(dest.rglob("*")):
            if file.is_file() and file.stat().st_size > 0:
                yield str(file.relative_to(dest)), file.read_bytes()
    finally:
        shutil.rmtree(dest, ignore_errors=True)


def archive_members(path: Path):
    suffix = path.suffix.lower()
    if suffix == ".zip":
        with zipfile.ZipFile(path) as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                yield info.filename, archive.read(info)
        return
    if suffix in {".gz", ".tgz"} and tarfile.is_tarfile(path):
        with tarfile.open(path, "r:*") as archive:
            for member in archive.getmembers():
                if not member.isfile():
                    continue
                extracted = archive.extractfile(member)
                if extracted is None:
                    continue
                yield member.name, extracted.read()
        return
    if suffix == ".gz":
        yield path.stem, gzip.decompress(path.read_bytes())
        return
    yield from seven_members(path)


def iter_archive(path: Path):
    for name, raw in archive_members(path):
        if not member_wanted(name):
            continue
        withcount = "withcount" in Path(name).name.lower()
        yield from iter_wordlist(raw, withcount)


def iter_json(path: Path):
    data = json.loads(decode_text(path.read_bytes()) or "")
    keys = ("pass", "user", "密码", "口令", "帐", "账")

    def walk(node, key: str = ""):
        if isinstance(node, dict):
            for child_key, child in node.items():
                yield from walk(child, str(child_key))
            return
        if isinstance(node, list):
            if any(token in key.lower() for token in keys):
                for child in node:
                    if isinstance(child, str):
                        item = child.strip()
                        if keep_text(item):
                            yield item, True
                return
            for child in node:
                yield from walk(child, key)
            return
        if isinstance(node, str) and any(token in key.lower() for token in ("pass", "密码", "口令")):
            item = node.strip()
            if keep_text(item):
                yield item, True

    yield from walk(data)


def markdown_secrets(line: str):
    if line.startswith("|"):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and cells[0].isdigit():
            yield from secret_pieces(cells[-1])
        return
    if "http://" in line.lower() or "https://" in line.lower():
        for match in re.finditer(r"密码(?:为)?\s*[:：]\s*([^\s，,（(]{1,128})", line):
            yield from secret_pieces(match.group(1))
        return
    for match in re.finditer(r"默认密码\s*[:：]?\s*([A-Za-z0-9_.@!#$%^&*+=?-]{1,64})", line):
        yield from secret_pieces(match.group(1))
    for match in re.finditer(r"密码(?:为)?\s*[:：]\s*([^\s，,（(]{1,128})", line):
        yield from secret_pieces(match.group(1))
    for match in re.finditer(
        r"([A-Za-z][A-Za-z0-9_.@-]{0,31})\s*/\s*([A-Za-z0-9_.@!#$%^&*+=?-]{1,64})",
        line,
    ):
        secret = match.group(2).strip()
        if keep_text(secret):
            yield secret


def secret_pieces(value: str):
    text = value.strip().strip("，,")
    if not text or text in {"空", "密码为空", "无", "未知"} or text.lower() in PLACEHOLDERS:
        return
    if text.lower().startswith(("http://", "https://")):
        return
    if "/" in text and " " not in text:
        parts = [part.strip() for part in text.split("/") if part.strip()]
        if len(parts) > 1 and all(keep_text(part) and len(part) <= 128 for part in parts):
            yield from parts
            return
    secret = pair_password(text)
    if secret and keep_text(secret):
        yield secret
        return
    if keep_text(text) and len(text) <= 128 and not any(char.isspace() for char in text):
        yield text


def iter_markdown(path: Path):
    text = decode_text(path.read_bytes()) or ""
    seen: set[str] = set()
    for line in text.splitlines():
        for secret in markdown_secrets(line):
            if secret not in seen:
                seen.add(secret)
                yield secret, True


def iter_csv(path: Path):
    raw = path.read_bytes()
    text = decode_text(raw)
    if text is None:
        return
    rows = list(csv.reader(io.StringIO(text)))
    header_at = None
    columns: list[int] = []
    for index, row in enumerate(rows[:15]):
        hit = [pos for pos, cell in enumerate(row) if password_header(cell)]
        if hit:
            header_at = index
            columns = hit
            break
    if header_at is None:
        yield from iter_lines(raw)
        return
    for row in rows[header_at + 1 :]:
        if row and row[0].lstrip().startswith("#"):
            continue
        for pos in columns:
            if pos >= len(row):
                continue
            for secret in field_passwords(row[pos]):
                if keep_text(secret):
                    yield secret, True


def column_index(ref: str) -> int:
    number = 0
    for char in ref:
        if not char.isalpha():
            break
        number = number * 26 + ord(char.upper()) - 64
    return number - 1


def xlsx_cell(cell: ET.Element, shared: list[str]) -> str:
    kind = cell.get("t")
    if kind == "inlineStr":
        return "".join(node.text or "" for node in cell.iter(SHEET_T)).strip()
    value = cell.find("m:v", SHEET_NS)
    if value is None or value.text is None:
        return ""
    if kind == "s":
        return shared[int(value.text)].strip()
    return value.text.strip()


def iter_xlsx(path: Path):
    with zipfile.ZipFile(path) as archive:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in root.findall("m:si", SHEET_NS):
                shared.append("".join(node.text or "" for node in item.iter(SHEET_T)))
        sheets = [
            name
            for name in archive.namelist()
            if name.startswith("xl/worksheets/sheet") and name.endswith(".xml")
        ]
        for name in sheets:
            root = ET.fromstring(archive.read(name))
            rows: list[list[tuple[int, str]]] = []
            for row in root.findall("m:sheetData/m:row", SHEET_NS):
                values: list[tuple[int, str]] = []
                for cell in row.findall("m:c", SHEET_NS):
                    ref = cell.get("r") or ""
                    text = xlsx_cell(cell, shared)
                    if text:
                        values.append((column_index(ref), text))
                rows.append(values)
            columns: list[int] = []
            header_at = None
            for index, row in enumerate(rows[:15]):
                hit = [pos for pos, text in row if password_header(text)]
                if hit:
                    header_at = index
                    columns = hit
                    break
            if header_at is None:
                continue
            chosen = set(columns)
            for row in rows[header_at + 1 :]:
                for pos, text in row:
                    if pos not in chosen:
                        continue
                    for secret in field_passwords(text):
                        if keep_text(secret):
                            yield secret, True


def collect(source: Path, raw_path: Path) -> dict:
    files = 0
    skipped = 0
    lines = 0
    credentials = 0
    with raw_path.open("wb") as handle:
        for path in sorted(source.rglob("*")):
            if not path.is_file() or not want(path):
                if path.is_file():
                    skipped += 1
                continue
            suffix = path.suffix.lower()
            if suffix in ARCHIVE_SUFFIXES:
                items = iter_archive(path)
            elif suffix == ".json":
                items = iter_json(path)
            elif suffix == ".md":
                items = iter_markdown(path)
            elif suffix == ".xlsx":
                items = iter_xlsx(path)
            elif suffix == ".csv":
                items = iter_csv(path)
            else:
                items = iter_lines(path.read_bytes())
            kept = 0
            for item, extracted in items:
                handle.write(item.encode("utf-8"))
                handle.write(b"\n")
                lines += 1
                kept += 1
                if extracted:
                    credentials += 1
            if kept == 0:
                skipped += 1
                print(f"skip {path.relative_to(source)}", flush=True)
                continue
            files += 1
            if files % 100 == 0:
                print(f"read {files} files, {lines} lines", flush=True)
    return {"files": files, "skipped": skipped, "lines": lines, "credentials": credentials}


def unique(raw_path: Path, unique_path: Path, temp: Path) -> None:
    if not raw_path.is_file():
        sys.exit(f"没有待排序文件 {raw_path}")
    print(f"raw {raw_path.stat().st_size} bytes", flush=True)
    env = os.environ.copy()
    env["LC_ALL"] = "C"
    chunks: list[Path] = []
    chunk_lines = 5_000_000
    index = 0
    handle = None
    count = 0

    def start() -> None:
        nonlocal handle, count, index
        path = temp / f"chunk-{index:04d}.txt"
        handle = path.open("wb")
        chunks.append(path)
        count = 0
        index += 1

    start()
    assert handle is not None
    with raw_path.open("rb") as source:
        for line in source:
            if count >= chunk_lines:
                handle.close()
                start()
            handle.write(line)
            count += 1
    handle.close()
    sorted_chunks: list[Path] = []
    for chunk in chunks:
        if chunk.stat().st_size == 0:
            chunk.unlink()
            continue
        target = chunk.with_suffix(".sorted")
        print(f"sort {chunk.name}", flush=True)
        subprocess.run(
            ["/usr/bin/sort", "-u", "-S", "1G", "-T", str(temp), "-o", str(target), str(chunk)],
            check=True,
            env=env,
        )
        chunk.unlink()
        sorted_chunks.append(target)
    print(f"merge {len(sorted_chunks)} chunks", flush=True)
    subprocess.run(
        [
            "/usr/bin/sort",
            "-m",
            "-u",
            "-S",
            "1G",
            "-T",
            str(temp),
            "-o",
            str(unique_path),
            *[str(path) for path in sorted_chunks],
        ],
        check=True,
        env=env,
    )
    for path in sorted_chunks:
        path.unlink(missing_ok=True)


def split(unique_path: Path, output: Path, max_bytes: int) -> list[dict]:
    parts: list[dict] = []
    index = 1
    handle = None
    size = 0
    count = 0
    total = 0

    def open_part() -> None:
        nonlocal handle, size, count, index
        if handle is not None:
            handle.close()
        name = f"part-{index:03d}.txt"
        path = output / name
        handle = path.open("wb")
        parts.append({"name": name, "bytes": 0, "lines": 0})
        size = 0
        count = 0
        index += 1

    open_part()
    assert handle is not None
    with unique_path.open("rb") as source:
        for line in source:
            if not line.strip():
                continue
            if size > 0 and size + len(line) >= max_bytes:
                parts[-1]["bytes"] = size
                parts[-1]["lines"] = count
                open_part()
            handle.write(line if line.endswith(b"\n") else line + b"\n")
            size += len(line if line.endswith(b"\n") else line + b"\n")
            count += 1
            total += 1
    if handle is not None:
        handle.close()
    if parts:
        parts[-1]["bytes"] = size
        parts[-1]["lines"] = count
        if count == 0:
            (output / parts[-1]["name"]).unlink(missing_ok=True)
            parts.pop()
    return parts


def main() -> None:
    args = parse_args()
    source = args.source.resolve()
    output = args.output.resolve()
    max_bytes = args.max_mb * 1024 * 1024
    if not source.is_dir():
        sys.exit(f"没有来源目录 {source}")
    if output == source or source in output.parents:
        sys.exit("输出目录不能放在来源目录里面")
    output.mkdir(parents=True, exist_ok=True)
    for old in output.glob("part-*.txt"):
        old.unlink()
    CACHE.mkdir(parents=True, exist_ok=True)
    raw_path = CACHE / "raw.txt"
    unique_path = CACHE / "unique.txt"
    print(f"read {source}", flush=True)
    stats = collect(source, raw_path)
    print(
        f"collected {stats['files']} files, {stats['lines']} lines, skipped {stats['skipped']}, credentials {stats['credentials']}",
        flush=True,
    )
    print("sort -u", flush=True)
    unique(raw_path, unique_path, CACHE)
    raw_path.unlink(missing_ok=True)
    parts = split(unique_path, output, max_bytes)
    unique_path.unlink(missing_ok=True)
    manifest = {
        "source": str(source.relative_to(ROOT)),
        "max_bytes": max_bytes,
        "input_files": stats["files"],
        "input_lines": stats["lines"],
        "skipped_files": stats["skipped"],
        "credential_passwords": stats["credentials"],
        "unique_lines": sum(part["lines"] for part in parts),
        "parts": parts,
    }
    (output / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        f"wrote {len(parts)} parts, {manifest['unique_lines']} unique lines -> {output.relative_to(ROOT)}",
        flush=True,
    )


if __name__ == "__main__":
    main()
