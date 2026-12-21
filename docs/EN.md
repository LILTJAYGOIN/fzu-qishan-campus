# Following the Arc to the Lake · 循弧入湖

[中文介绍](../README.md) · [Full film · 6:55](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/FZU-Qishan-1080p.mp4) · [Siqin Lake · 1:30](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/Siqin-Lake-90s.mp4) · [All downloads](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/tag/v1.0.0)

![The library and twin bridges at Siqin Lake](media/lake.jpg)

The rain has just stopped. The camera lifts off from Wenyuan Road in Fuzhou, turns toward the colleges on the left, then looks back at a long arc of teaching buildings. After a pass over Yiqing Lake and the northern courtyards, it returns to the east gate. The library tower holds steady as the camera glides along Jiaxi Avenue, crosses Wolong Bridge and slows at the sundial. A wide retreat reveals the lake. The flight ends above the running track.

This is an independent 3D interpretation of part of Fuzhou University's Qishan Campus. All 9,960 frames follow one virtual camera. The 43 timeline markers are navigation points. The music and sound design follow the camera, from bicycle bells on the road to footsteps by the water. The film has no narration.

| Wenyuan Road | Teaching buildings | Zijin Building |
|---|---|---|
| ![A view along the tree-lined road](media/1b_117.jpg) | ![Looking back at the arc of teaching buildings](media/3a_219.jpg) | ![Looking towards the red lettering](media/5b_094.jpg) |
| **Jinjiang Building** | **First athletics field** | **A last look back** |
| ![Jinjiang tower](media/6e_080.jpg) | ![The red running track](media/9c_181.jpg) | ![Distant view over the campus](media/9d_525.jpg) |

## Watch, edit or rebuild

- Download either MP4 above. The main film is 1920 × 1080, 24 fps, BT.709, with a 1920 × 804 picture and stereo audio. The 90-second film has its own ending.
- Download the source archive and open [index.html](../index.html) locally for an 18-second preview. Select the full film with “载入正片” to enable chapter jumps and precise frame comparisons. No files are sent to a server.
- To edit, extract the [standalone Blender package](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/Qishan-Blender-R4.zip). Open the .blend under `工程` in Blender 5.3.0 with its textures in place. Units are metres, X east, Y north, Z up. Add one to film frame indices for Blender. The film uses a custom OpenGL renderer, so Blender's native shading differs.
- To render a frame or rebuild, put the [runtime archive](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/Qishan-Assets-R4.zip) in `downloads/` in a fresh source checkout. Use Windows x64 and Python 3.14.6 with the pinned dependencies. An OpenGL 4.3 context is needed for rendering. Full regeneration also uses Windows fonts.
- [Audio archive](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/After-Rain-Sound-F1B.zip) includes stereo music and ambience stems, the 48 kHz float master, sampled notes and font licenses. The full-frame, graded, silent edit master is supplied in [part one](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/Qishan-Clean-F2.mp4.001) and [part two](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/Qishan-Clean-F2.mp4.002). Use `python tools/verify.py --join-clean` with both in `downloads/`.
- Original survey references, third-party campus photos, raw takes and production caches are excluded. See the [Chinese build and verification notes](BUILD.md), [seven revisions](CHANGES.md), [credits](../CREDITS.md) and [checksums](../SHA256SUMS).

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r 制作/requirements.txt
.\.venv\Scripts\python.exe tools/setup_assets.py
.\.venv\Scripts\python.exe tools/frame.py 914 --quality full
```

The example renders Jiaxi Building at 00:38.083. The output is a full-frame test without final title cards, shot-specific composites or widescreen extensions. Run `tools/rebuild.py` to reconstruct the geometry and compare every archive member with the release baseline.

## Authorship

LILTJAYGOIN defined the area, flight, composition and acceptance criteria, directed corrections and approved the film. OpenAI Codex assisted with software, 3D modelling, virtual cinematography, rendering, editing, grading, music, sound design, review and publication. No real drone footage is presented. This project has no official university affiliation.

Code is under [MIT](../LICENSE). Original creative material is available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) to the extent the project can grant these rights. See [CREDITS](../CREDITS.md) for third-party exceptions and attribution.
