"""在全新 Blender 后台进程中，把 R4 数值网格导出为可编辑的场景。"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "制作"))


def main():
    import bpy
    import import_blend
    if not bpy.app.background or bpy.data.filepath:
        raise SystemExit("请在空白的 Blender 后台进程中运行")
    source = ROOT / "工程/qishan_R4.zip"
    output = ROOT / "工程/Qishan-R4-export.blend"
    if not source.is_file():
        raise FileNotFoundError("请先运行 python tools/setup_assets.py")
    if output.exists():
        raise FileExistsError(output)
    import_blend.main(output, set(), source.stem)


if __name__ == "__main__":
    main()
