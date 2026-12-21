# 打开场景与复建工程

[返回介绍](../README.md) · [下载 v1.0.0](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/tag/v1.0.0) · [查看同帧对照](CHANGES.md)

## 按用途选择

| 用途 | 需要的内容 | 入口 |
| --- | --- | --- |
| 观看 | 任选一部 MP4 | 用播放器直接打开 |
| 离线放映与对照 | 源码，正片可选 | 双击根目录的 `index.html` |
| 编辑已有场景 | 只需 `Qishan-Blender-R4.zip` | 解压，打开 `工程/循弧入湖_工作版_AV11_R4.blend` |
| 还原全幅净片 | 源码和净片两卷 | `python tools/verify.py --join-clean` |
| 试拍、导出 Blender 或复建 | 源码和 `Qishan-Assets-R4.zip` | `python tools/setup_assets.py` |
| 查看分轨和母带 | `After-Rain-Sound-F1B.zip` | 用音频软件打开解压后的 WAV |
| 复核混音 | 源码、声音包和 FFmpeg | `python tools/setup_assets.py --sound` |

## 打开 Blender

先把场景压缩包完整解压到独立目录。保留 `工程` 下的贴图和子目录。用 Blender 5.3.0 打开场景，可关闭脚本自动运行。无需安装 Python 包。大型实例场景建议先用实体显示模式。按小键盘 0 切换相机视图。打开叠加层后，可以在视图里选取模型。

- 大纲按片区组织。编号 90 和 91 的集合保存部件原型和动作源。修改原型会影响多个实例。只想移动一棵树时，请编辑对应放置对象的点。
- 坐标单位为米。X 向东，Y 向北，Z 向上。地面是相对标高。局部底图坐标满足 `u = 430 + 0.739665x`、`v = 790 − 0.739665y`。新增片区请沿用原点和方向。
- 全片 24 fps。Blender 第 1 至 9,960 帧对应影片第 0 至 9,959 帧。相机位置、方向、镜头和对焦距离均有可编辑曲线。
- 在 Blender 里另存的改动只属于该文件。程序化网格和 Blender 之间是单向导出。要改变摄影程序的输出，请改生成源码或网格，再导出场景。
- 原生材质便于编辑。影片中的薄叶透光、水面、玻璃倒影、湿地、路面和风动还依赖 [OpenGL 摄影程序](../制作/fullflight.py) 与 [着色器](../制作/gl)。直接按 F12 无法复现成片。

## 准备源码

下载发行页的源代码 ZIP 并解压，或使用下列命令。建议路径短一些，例如 `D:\Campus`。项目包含中文文件名，解压工具应支持 UTF-8。以下命令以 Windows PowerShell 为例，在仓库根目录运行。

```powershell
git clone --depth 1 --branch v1.0.0 https://github.com/LILTJAYGOIN/fzu-qishan-campus.git
Set-Location fzu-qishan-campus
New-Item -ItemType Directory -Name downloads
```

把选定的附件原样放进 `downloads`。不要把工程包直接解压到仓库根目录。多个附件自带 README 和许可文件。导入工具会比对 [SHA-256 清单](../SHA256SUMS)，仅提取必要文件，跳过相同文件，在发现冲突时停止。用 `--folder` 可以指定已有的下载目录。

校验和导入工具仅使用 Python 3.11 或更新版本的标准库。已下载部分附件也可以运行校验。传入 `--all` 会要求七个附件齐全。

```powershell
python tools/verify.py
```

## 合并净片

将 `Qishan-Clean-F2.mp4.001` 和 `Qishan-Clean-F2.mp4.002` 放在同一下载目录。两卷按字节拆分，单独打开无法完整播放。另留至少 2.2 GiB 空间。

```powershell
python tools/verify.py --join-clean
```

生成 `downloads/Qishan-Clean-F2.mp4`，合并时不转码。文件应为 2,255,525,442 字节，SHA-256 为 `0ff8353be3e99c13e623160810db04934630a0badee3fb13d8fcd4142fce8db1`。

这份净片已经过 F2 调色和局部修订。用 BT.709、视频范围、方形像素导入剪辑软件。与声音母带从零点对齐。不要再套一次 AfterRain 曲线。16∶9 净片与宽银幕正片有取景差异。后者部分画面用同帧侧幅补宽，无法单靠裁边从净片逐像素得到。

## 试拍一帧

程序实测环境为 Windows x64、CPython 3.14.6、OpenGL 4.3 和 NVIDIA GeForce RTX 3050 Ti Laptop GPU。试拍和重新建模使用 [固定版本依赖](../制作/requirements.txt)。可编辑场景、播放器与校验工具无需这一组依赖。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r 制作/requirements.txt
.\.venv\Scripts\python.exe tools/setup_assets.py
.\.venv\Scripts\python.exe 制作/cameras.py
.\.venv\Scripts\python.exe tools/frame.py 914 --quality full
```

输出为 `out/00914-full-graded.png`。省略 `--quality full` 时用 4 / 2 / 1 个采样预览。完整测试使用 48 个像面、12 个水面反射和 6 个路面反射采样。加 `--raw` 跳过显示曲线。程序拒绝覆盖同名图片。它输出 R4 全幅图，不包含后期侧幅、标题和逐段的局部补摄合成。

只想重新导出 Blender 时，导入素材包后直接用 Blender 自带的 Python。将下行的 `blender` 换成可执行文件路径也可以。

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/export_blend.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 工程/Qishan-R4-export.blend -P 制作/blend_verify.py -- qishan_R4.zip
```

导出结果与核验报告分别在 `工程` 和 `核验/工程` 下。请使用空白后台进程。请勿在打开了待保存项目的交互会话中运行导出脚本。

## 从源码重建至 R4

安装工程输入后，另留 3 GiB 以上空间。实测使用了 Windows 的黑体、楷体和 Arial 等字体。其他机器缺字或字体版本不同都可能导致标牌轮廓变化。要绕过系统字体依赖，可直接试拍随包提供的 R4 网格。

```powershell
.\.venv\Scripts\python.exe tools/rebuild.py
```

脚本在 `out/rebuild` 生成一份新工程，只带生成源码、模型输入、纹理和预先提取的几何表。它不复制预生成的网格、步态、水域或湿度输出。四步修订依次执行，每一步都校验 ZIP 内的条目与内容。ZIP 写入日期可以不同。参考摘要见 [mesh_reference.json](../tools/mesh_reference.json)。

| 顺序 | 入口 | 改动 |
| --- | --- | --- |
| AV11 | [make.py](../制作/make.py) | 基础场景、人物、植被与环境 |
| W09R1 | [实墙.py](../工程/修订/W09R1/实墙.py) | 嘉锡楼后翼五层实墙和设备 |
| W09R2 | [收口.py](../工程/修订/W09R2/收口.py) | 窗台、墙脚和院落 |
| R3 | [收边.py](../工程/修订/R3/收边.py) | 紫金楼与 63 号楼的端墙、套叠和窗洞 |
| R4 | [湖岸.py](../工程/修订/R4/湖岸.py) | 益清湖、停车排、亭前和弧堤步道 |

最终输出为 `out/rebuild/工程/qishan_R4.zip`。复建工具默认对照本次发行的固定几何。做自己的改动时，可使用 `tools/rebuild.py --base-only --name variant1` 单独生成修改过的基础版。后续四项修订针对特定面序，改过几何后应重新核对面序与位置。请勿关闭断言或强行套用。

[制作/data](../制作/data) 包含场景输入表。题字使用场景内已提取的几何轮廓，无需研究照片。`工作台/un-*` 是解码过的部件输入。正常复建无需联网，也无需 Node.js。[unmesh.mjs](../制作/unmesh.mjs) 仅记录最初的导入流程，当时使用 meshoptimizer 1.3.0 与 three 0.181.2。

## 校验声音

声音包可单独解压使用。若要复算母带，安装 Python 依赖，确保 FFmpeg 可从命令行调用。制作与核验使用 FFmpeg 9.1。

```powershell
.\.venv\Scripts\python.exe tools/setup_assets.py --sound
.\.venv\Scripts\python.exe tools/remaster.py
```

[母带程序](../tools/remaster.py)读取乐队和环境两条 32 位浮点 WAV，按 F1B 的方式相加，执行 26 Hz 高通、首尾淡化、响度测量和限幅。预混与母带都核对文件摘要。最终文件在 `out/mix/雨线_连飞变奏.wav`。做自己的混音时，请将两个分轨对齐，关闭另一路母带监听。

## 复验记录

发布前在独立目录检查了这套源码和附件。未使用底图原件、实景照片或原工程的网格缓存。

- 重新生成 AV11、W09R1、W09R2、R3、R4。五版各 2,247 个条目的内容摘要均与验收归档一致。水域、湿度和步态也通过校验。
- 解压场景、另从数值网格导出场景，各自用 Blender 5.3.0 后台重开。两次检查均匹配 62 个相对贴图路径、2,046 个对象、9,960 帧相机轨迹、1,660 次人物动作采样，无相机切换。
- 用公开版试拍第 914 帧，确认后翼实墙没有悬空窗扇或外机。净片合并后与原文件 SHA-256 相同。
- F1B 母带复算后与原件 SHA-256 相同。响度 −16.0 LUFS，真峰值 −2.24 dBTP。
- 在 Chromium 中检查 18 秒预览、九个地点、七个修订帧、移动和桌面宽度，以及误选 90 秒短片时的提示。

### 复现范围

本版提供场景复建、单帧摄影、Blender 导出、净片与母带。早期分卷和补摄算法随源码保存，部分历史脚本需要未分发的 75 卷原摄影、侧幅、核验记录和阶段文件。仓库不提供从这些原卷重新合成完全相同的宽银幕正片的一键流程。继续剪辑请用修订后的净片。场景只复原部分教学区，背面、远景和部分设施为推定。
