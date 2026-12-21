"""核验发行附件并安装工程输入。仅用 Python 标准库，全程离线。"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def checksums(data: str) -> dict[str, str]:
    result = {}
    for line in data.splitlines():
        digest, name = line.split("  ", 1)
        if name in result or len(digest) != 64 or len(bytes.fromhex(digest)) != 32:
            raise ValueError(f"校验表异常 {name!r}")
        result[name] = digest
    return result


def safe_target(name: str) -> Path:
    if any(c in name for c in ("\\", ":", "\0")) or any(x in ("", ".", "..") for x in name.split("/")):
        raise ValueError(name)
    target = ROOT / name
    if target.resolve() != target or not target.resolve().is_relative_to(ROOT):
        raise ValueError(f"目标必须位于工程内且不能穿过链接 {name}")
    return target


def install(source: Path, sound: bool) -> None:
    sums = checksums((ROOT / "SHA256SUMS").read_text("utf-8"))
    name = "After-Rain-Sound-F1B.zip" if sound else "Qishan-Assets-R4.zip"
    path = source / name
    if not path.is_file():
        raise SystemExit(f"缺少 {path}，请从 v1.0.0 发行页下载")
    if sha(path) != sums[name]:
        raise SystemExit(f"{name} 摘要有误，已停止")
    prefixes = ("剪辑/声音/", "剪辑/字稿/") if sound else ("工程/", "工作台/un-")
    with zipfile.ZipFile(path) as arc:
        files = checksums(arc.read("files.sha256").decode("utf-8"))
        pending = {}
        checked = 0
        for entry, expected in files.items():
            if not entry.startswith(prefixes):
                continue
            target = safe_target(entry)
            if target.exists():
                if not target.is_file() or sha(target) != expected:
                    raise SystemExit(f"保留现有文件，不覆盖有差异的 {entry}。请使用干净的源码目录")
                checked += 1
            else:
                pending[entry] = target
        required = sum(arc.getinfo(k).file_size for k in pending)
        if shutil.disk_usage(ROOT).free < required + 16 * 1024 ** 2:
            raise SystemExit(f"空间不足。至少需要 {required / 1024**3:.2f} GiB")
        for entry, target in pending.items():
            target.parent.mkdir(parents=True, exist_ok=True)
            with arc.open(entry) as src, target.open("xb") as out:
                shutil.copyfileobj(src, out, length=1024 ** 2)
            if sha(target) != files[entry]:
                raise OSError(f"写入后摘要有误 {entry}")
    print(f"{name} 核验通过。新写入 {len(pending)} 项，原有 {checked} 项一致")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--folder", type=Path, default=ROOT / "downloads", help="本地附件目录")
    ap.add_argument("--sound", action="store_true", help="单独导入声音和字体")
    args = ap.parse_args()
    install(args.folder.resolve(), args.sound)
