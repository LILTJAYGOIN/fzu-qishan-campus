"""校验已下载的附件。可选将两段净片无损还原成 MP4，不需要 FFmpeg。"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path
from setup_assets import ROOT, checksums, sha

CLEAN = "Qishan-Clean-F2.mp4"
CLEAN_SIZE = 2255525442
CLEAN_SHA256 = "0ff8353be3e99c13e623160810db04934630a0badee3fb13d8fcd4142fce8db1"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--folder", type=Path, default=ROOT / "downloads")
    ap.add_argument("--all", action="store_true", help="要求清单中的附件齐全")
    ap.add_argument("--join-clean", action="store_true", help="将 .001 与 .002 合并并核验净片摘要")
    args = ap.parse_args()
    base = args.folder.resolve()
    expected = checksums((ROOT / "SHA256SUMS").read_text("utf-8"))
    found = set()
    for name, value in expected.items():
        path = base / name
        if not path.is_file():
            continue
        if sha(path) != value:
            raise SystemExit(f"摘要不符 {name}")
        print(f"通过  {name}", flush=True)
        found.add(name)
    if not found:
        raise SystemExit(f"未找到发行附件，请检查 {base}")
    if args.all and set(expected) != found:
        raise SystemExit("缺少 " + ", ".join(sorted(set(expected) - found)))
    print(f"已核对 {len(found)} / {len(expected)} 个附件")
    if not args.join_clean:
        return
    parts = [CLEAN + ext for ext in (".001", ".002")]
    if not set(parts).issubset(found):
        raise SystemExit("需要两个已通过校验的分卷")
    target = base / CLEAN
    if target.exists():
        if target.is_file() and sha(target) == CLEAN_SHA256:
            print(f"已有相同净片 {target}")
            return
        raise SystemExit(f"保留已有文件 {target}")
    if shutil.disk_usage(base).free < CLEAN_SIZE + 16 * 1024 ** 2:
        raise SystemExit("请至少预留 2.2 GiB 空间")
    with target.open("xb") as dest:
        for part in parts:
            with (base / part).open("rb") as src:
                shutil.copyfileobj(src, dest, length=4 * 1024 ** 2)
    if target.stat().st_size != CLEAN_SIZE or sha(target) != CLEAN_SHA256:
        raise SystemExit("文件合并后复查失败")
    print(f"净片核验通过 {target}")


if __name__ == "__main__":
    main()
