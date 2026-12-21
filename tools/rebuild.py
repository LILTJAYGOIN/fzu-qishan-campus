"""在独立目录重建 AV11，逐版校对至 R4。保留发行原件。"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from mesh_hash import mesh_digest

ROOT = Path(__file__).resolve().parents[1]
REF = json.loads(Path(__file__).with_name("mesh_reference.json").read_bytes())
PATCHES = (
    ("W09R1", "实墙.py"),
    ("W09R2", "收口.py"),
    ("R3", "收边.py"),
    ("R4", "湖岸.py"),
)


def check(out: Path, name: str) -> None:
    got = mesh_digest(out / "工程" / name)
    print(name, got["members"], got["content_sha256"], flush=True)
    if got != REF[name]:
        raise SystemExit(f"{name} 的条目与验收版不一致。保留输出供对照。请核对依赖版本、系统字体、平台及源码换行")


def build(label: str, base_only: bool) -> None:
    if not label.isalnum():
        raise SystemExit("请用字母或数字作为目录名")
    if sys.flags.optimize or os.getenv("PYTHONOPTIMIZE"):
        raise SystemExit("复建需要启用断言。请关闭 -O 和 PYTHONOPTIMIZE")
    if not (ROOT / "工作台/un-cyclist.glb.bin").is_file():
        raise SystemExit("请先运行 python tools/setup_assets.py")
    out = ROOT / "out" / label
    if out.resolve() != out or out.exists():
        raise SystemExit(f"请用 --name 另选一个全新的输出目录。保留 {out}")
    out.mkdir(parents=True)
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "qishan.json")
    for sub in ("制作", "工程/修订", "工程/部件", "工程/表面"):
        shutil.copytree(ROOT / sub, out / sub, ignore=ignore)
    (out / "工作台").mkdir()
    for pattern in ("工程/叶簇*.png", "工程/*puresky*.hdr", "工作台/un-*.bin", "工作台/un-*.rgba"):
        for source in ROOT.glob(pattern):
            shutil.copyfile(source, out / source.relative_to(ROOT))
    env = dict(os.environ, PYTHONUTF8="1", OPENBLAS_NUM_THREADS="2", PYTHONDONTWRITEBYTECODE="1")

    def run(*args: str) -> None:
        subprocess.run([sys.executable, "-u", *args], cwd=out, env=env, check=True)

    run("制作/make.py")
    if base_only:
        print("已生成自定义基底，未执行针对固定几何的后续修订", out)
        return
    for name in ("qishan.zip", "步态.npz", "湿度分布.npz", "水域.npz"):
        check(out, name)
    for revision, module in PATCHES:
        (out / "核验/修订" / revision).mkdir(parents=True)
        if revision == "W09R1":
            # 上方已比对全部文件名和解压后的 SHA-256。ZIP 的写入日期可能不同。
            run("-c", "import sys;sys.path.insert(0,'工程/修订/W09R1');"
                "import 实墙 as wall;wall.SHA=wall.sha(wall.SOURCE);wall.make()")
        else:
            run(f"工程/修订/{revision}/{module}")
        check(out, f"qishan_{revision}.zip")
    print("R4 复建完成，各版内容摘要均一致", out / "工程/qishan_R4.zip")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", default="rebuild", help="out 目录下的新文件夹名")
    parser.add_argument("--base-only", action="store_true", help="只生成 AV11 基础模型，适合修改源码后测试")
    args = parser.parse_args()
    build(args.name, args.base_only)
