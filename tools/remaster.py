"""用片中保留的乐队与拟音分轨重建 F1B 混音母带。"""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "剪辑/声音"
sys.path.insert(0, str(ROOT / "制作"))


def main() -> None:
    tracks = [AUDIO / "F1B/分轨/雨后_校园.wav", AUDIO / "F1/分轨/雨线_乐队.wav"]
    if not all(t.is_file() for t in tracks):
        raise SystemExit("请先运行 python tools/setup_assets.py --sound")
    from flow_audio import get, put, master, filehash, listen
    from chamber import fade, noise_filter
    refs = json.loads((AUDIO / "F1B/合成来源.json").read_bytes())["工程依赖"]
    for path in tracks:
        if filehash(path) != refs[path.relative_to(ROOT).as_posix()]:
            raise SystemExit(f"输入分轨与发行版本不同 {path.name}")
    out = ROOT / "out" / "mix"
    if out.exists():
        raise SystemExit(f"保留已有输出 {out}")
    (out / "分轨").mkdir(parents=True)
    mix = get(AUDIO / "F1B", "雨后_校园").copy()
    mix += get(AUDIO / "F1", "雨线_乐队")
    put(out, "预混", fade(noise_filter(mix, 26, "high"), .076, .762))
    del mix
    if filehash(out / "分轨/预混.wav") != refs["剪辑/声音/F1B/分轨/预混.wav"]:
        raise SystemExit("预混与参考不同，请核对 NumPy 和 SciPy 版本")
    master(out)
    if filehash(listen(out)) != refs["剪辑/声音/F1B/雨线_连飞变奏.wav"]:
        raise SystemExit("已生成母带，摘要与发行版本有差异。请核对 FFmpeg 版本及测量结果")
    print("母带摘要一致", listen(out))


if __name__ == "__main__":
    main()
