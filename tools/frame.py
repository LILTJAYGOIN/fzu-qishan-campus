"""由 R4 网格和 CF6 摄影机生成一张 1920 × 1080 全幅测试图。"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "制作"))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("frame", type=int, help="从零开始的帧号，0 到 9959")
    ap.add_argument("--quality", choices=("preview", "full"), default="preview",
                    help="preview 为快速测试，full 使用拍摄时的 48/12/6 采样")
    ap.add_argument("--raw", action="store_true", help="跳过显示曲线")
    args = ap.parse_args()
    if not 0 <= args.frame < 9960:
        ap.error("帧号应为 0 至 9959")
    if not (ROOT / "工程/qishan_R4.zip").is_file():
        ap.error("请先执行 python tools/setup_assets.py")
    suffix = "raw" if args.raw else "graded"
    path = ROOT / "out" / f"{args.frame:05d}-{args.quality}-{suffix}.png"
    if path.exists():
        ap.error(f"已有输出 {path}，请先另行保存")
    from fullflight import Photography
    from finishlook import grade
    from PIL import Image
    samples = (48, 12, 6) if args.quality == "full" else (4, 2, 1)
    camera = Photography(probes=2, scene="qishan_R4")
    image = camera.image(args.frame, *samples)
    if not args.raw:
        image = grade(image)
    path.parent.mkdir(exist_ok=True)
    with path.open("xb") as output:
        Image.fromarray(image).save(output, format="PNG")
    print(path)


if __name__ == "__main__":
    main()
