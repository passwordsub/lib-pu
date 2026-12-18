#!/usr/bin/env python3
"""把 sources.json 里列出的上游目录下载到 dicts/。

用 git 部分克隆 + sparse-checkout：只传输 include 里的路径，
不会把上游仓库的其他目录一起拉下来。解析到的 commit 写进 sources.lock.json。
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources.json"
LOCK = ROOT / "sources.lock.json"
CACHE = ROOT / ".cache" / "upstream"


def run(cmd: list[str], cwd: Path | None = None) -> None:
    if len(cmd) > 12:
        print(f"+ {cmd[0]} {' '.join(cmd[1:4])} ... ({len(cmd) - 1} args)", flush=True)
    else:
        print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=cwd, check=True)


def git_output(cmd: list[str], cwd: Path) -> str:
    return subprocess.check_output(cmd, cwd=cwd, text=True).strip()


def require_git() -> None:
    out = subprocess.check_output(["git", "--version"], text=True).strip()
    version = out.split()[-1]
    major, minor = (int(part) for part in version.split(".")[:2])
    if (major, minor) < (2, 25):
        sys.exit(f"需要 git >= 2.25 才能用 sparse-checkout，当前是 {version}")


def cone_path(path: str) -> str:
    """cone 模式只接受目录。带扩展名的路径按文件处理，检出它所在的目录。"""
    name = Path(path).name
    if "." in name:
        parent = Path(path).parent
        if str(parent) not in ("", "."):
            return parent.as_posix()
    return path


def ensure_checkout(src: dict) -> Path:
    dest = CACHE / src["id"]
    url = src["url"]
    ref = src["ref"]
    fresh = not (dest / ".git").exists()
    if fresh:
        if dest.exists():
            shutil.rmtree(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        run(
            [
                "git",
                "clone",
                "--filter=blob:none",
                "--sparse",
                "--depth",
                "1",
                "--branch",
                ref,
                "--no-checkout",
                url,
                str(dest),
            ]
        )
    else:
        run(["git", "fetch", "--depth", "1", "origin", ref], cwd=dest)
    root_files: list[str] = []
    folders: list[str] = []
    loose_files: list[str] = []
    for item in src["include"]:
        path = item["path"]
        parent = Path(path).parent
        if item.get("kind") == "file":
            loose_files.append(path)
            continue
        if "." in Path(path).name and str(parent) in ("", "."):
            root_files.append(path)
            continue
        folder = cone_path(path)
        if folder not in folders:
            folders.append(folder)
    if root_files:
        # 仓库根上的文件不能用 cone：父目录就是整仓。改用逐文件模式。
        patterns = [f"/{path}" for path in root_files]
        for folder in folders:
            folder = folder.strip("/")
            # 无扩展名的根路径可能是文件（例如 LICENSE），两种模式都写上。
            patterns.append(f"/{folder}")
            patterns.append(f"/{folder}/")
        run(["git", "sparse-checkout", "set", "--no-cone", *patterns], cwd=dest)
        run(["git", "checkout", "--detach", "HEAD" if fresh else "FETCH_HEAD"], cwd=dest)
    elif folders:
        run(["git", "sparse-checkout", "set", "--cone", *folders], cwd=dest)
        run(["git", "checkout", "--detach", "HEAD" if fresh else "FETCH_HEAD"], cwd=dest)
    elif not fresh:
        run(["git", "checkout", "--detach", "FETCH_HEAD"], cwd=dest)
    for path in loose_files:
        target = dest / path
        target.parent.mkdir(parents=True, exist_ok=True)
        data = subprocess.check_output(["git", "show", f"HEAD:{path}"], cwd=dest)
        target.write_bytes(data)
        print(f"  blob {path}: {len(data)} bytes")
    return dest


def copy_entry(src_path: Path, dest: Path, *, wipe: bool) -> None:
    if src_path.is_dir():
        if dest.exists():
            shutil.rmtree(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src_path, dest, ignore=shutil.ignore_patterns(".git"))
        return
    if wipe and dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_path, dest / src_path.name)


def measure(path: Path) -> dict:
    files = 0
    size = 0
    for item in path.rglob("*"):
        if item.is_file():
            files += 1
            size += item.stat().st_size
    return {"files": files, "bytes": size}


def sync_source(src: dict) -> dict:
    checkout = ensure_checkout(src)
    commit = git_output(["git", "rev-parse", "HEAD"], checkout)
    copied = []
    wiped_file_dests: set[Path] = set()
    for item in src["include"]:
        src_path = checkout / item["path"]
        if not src_path.exists():
            sys.exit(f"{src['id']}@{commit} 里没有 {item['path']}")
        dest = ROOT / item["dest"]
        if src_path.is_file():
            copy_entry(src_path, dest, wipe=dest not in wiped_file_dests)
            wiped_file_dests.add(dest)
            target = dest / src_path.name
            stat = {"files": 1, "bytes": target.stat().st_size}
        else:
            copy_entry(src_path, dest, wipe=True)
            stat = measure(dest)
        copied.append({"path": item["path"], "dest": item["dest"], **stat})
        print(f"  {item['path']} -> {item['dest']}: {stat['files']} files, {stat['bytes']} bytes")
    downloaded = []
    for item in src.get("downloads") or []:
        dest = ROOT / item["dest"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        print(f"  download {item['url']} -> {item['dest']}", flush=True)
        request = urllib.request.Request(item["url"], headers={"User-Agent": "lib-pu"})
        with urllib.request.urlopen(request) as response, dest.open("wb") as handle:
            shutil.copyfileobj(response, handle)
        stat = {"files": 1, "bytes": dest.stat().st_size}
        downloaded.append({"url": item["url"], "dest": item["dest"], **stat})
        print(f"  {item['dest']}: {stat['bytes']} bytes")
    return {
        "id": src["id"],
        "url": src["url"],
        "ref": src["ref"],
        "commit": commit,
        "include": copied,
        "downloads": downloaded,
    }


def main() -> None:
    os.environ.setdefault("GIT_TERMINAL_PROMPT", "0")
    require_git()
    spec = json.loads(SOURCES.read_text(encoding="utf-8"))
    lock = {
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sources": [sync_source(src) for src in spec["sources"]],
    }
    LOCK.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {LOCK.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
