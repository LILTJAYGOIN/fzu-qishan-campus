# 循弧入湖 · 福州大学旗山校区

**一场初夏阵雨过后，沿一条连续的航线，从文源路飞到思勤湖。**

[下载正片 · 06:55](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/FZU-Qishan-1080p.mp4)　[《思勤湖》短片 · 01:30](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/Siqin-Lake-90s.mp4)　[Blender 场景](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/Qishan-Blender-R4.zip)　[全部附件](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/tag/v1.0.0)　[English](docs/EN.md)

[![夕阳下的图书馆与思勤湖双桥，画面来自本项目的三维场景](docs/media/lake.jpg)](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/tag/v1.0.0)

《循弧入湖》是一部**由 AI 参与制作的独立三维短片**。我们在虚拟场景中复原了福州大学旗山校区的部分教学区。片中的飞行、树影、行人和雨后水面都由三维场景生成。作品没有使用真实无人机航拍镜头，也不代表校方。

沿着湿漉漉的文源路起飞，镜头先转向左侧学院。等屋檐和树梢退到身后，公共教学楼的弧线才在回望中展开。飞过益清湖和北侧院楼，绕到东门，图书馆的钟楼就成了前方的路标。过卧龙桥，越过日晷，摄影机放慢、退开，桥、湖面和倒影进入同一个画框。最后越过致知湖，在第一田径场上方回望来路。

一台虚拟摄影机走完 **415 秒、9,960 帧**。沿途设置 43 个定位点，飞行速度和云台观察方向分别控制。音乐《雨线》跟着视线走。到图书馆前，弦乐慢慢让出空间，能听见湿石上的脚步和桥下的水声。

| 西侧学院 · 00:47 | 益清湖 · 01:58 | 东门 · 04:08 |
| --- | --- | --- |
| ![学院台阶与树影](docs/media/2e_118.jpg) | ![益清湖水湾](docs/media/4c_108.jpg) | ![东门校名石与主轴](docs/media/7b_284.jpg) |
| **嘉锡大道 · 04:25** | **卧龙桥 · 04:52** | **思勤湖 · 05:25** |
| ![嘉锡大道低空推进](docs/media/7c_265.jpg) | ![越过卧龙桥](docs/media/8a_108.jpg) | ![退向思勤湖](docs/media/8c_146.jpg) |

## 从哪里开始

| 想做的事 | 下载内容 |
| --- | --- |
| 看整部片子 | [正片 MP4](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/FZU-Qishan-1080p.mp4) · 1.10 GiB。1920 × 1080，24 fps，BT.709，2.39∶1 有效画幅，立体声。 |
| 只看图书馆一段 | [《思勤湖》MP4](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/Siqin-Lake-90s.mp4) · 210 MiB。独立收尾的 90 秒短片。 |
| 在 Blender 中改模型、看相机 | [R4 场景与 62 张贴图](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/Qishan-Blender-R4.zip) · 575 MiB。完整解压即可打开，无需下载其他附件。 |
| 修改源码、重建网格、试拍一帧 | [源码](https://github.com/LILTJAYGOIN/fzu-qishan-campus/archive/refs/tags/v1.0.0.zip)和 [R4 工程输入](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/Qishan-Assets-R4.zip) · 519 MiB。[复建步骤](docs/BUILD.md)。 |
| 改编音乐或重混 | [音乐、环境声、母带及采样](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/After-Rain-Sound-F1B.zip) · 519 MiB。48 kHz，32 位浮点双声道 WAV。[逐音表](剪辑/声音/F1B/连飞逐音.csv)。 |
| 重新剪辑 | 下载 [净片第一卷](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/Qishan-Clean-F2.mp4.001) 与 [第二卷](https://github.com/LILTJAYGOIN/fzu-qishan-campus/releases/download/v1.0.0/Qishan-Clean-F2.mp4.002)，按[说明合并](docs/BUILD.md#合并净片)。完整 16∶9，已调色、无黑边、无片名、无声。 |

**只需下载自己要用的附件。** 先看 [18 秒选段](docs/media/lake-18s.mp4)也可以。下载源码并解压后，双击 [index.html](index.html) 即可离线看片。点「载入正片」选择下载的 `FZU-Qishan-1080p.mp4`，再点九处地点即可跳转。页面下方可拖动查看七组初拍与交付画面的差异。

## 一个镜头是怎样改出来的

在第 914 帧，摄影机擦过嘉锡楼后翼。早期模型按整排窗格布置立面，实墙中段还挂着半开的窗扇、外机和短窗台。复核时，我们在五层墙面上逐层划出没有窗洞的范围，重新布置两侧窄窗的设备，再修正相邻院落和墙脚。两张图用了相同的拍摄时刻和显示曲线。

| 初拍 · 00:38.083 | 交付 · 00:38.083 |
| --- | --- |
| [![初拍，墙面有残留构件](docs/media/before-914.jpg)](docs/media/before-914.jpg) | [![交付，实墙已重新生成](docs/media/after-914.jpg)](docs/media/after-914.jpg) |

[实墙修订](工程/修订/W09R1/实墙.py) · [院落收口](工程/修订/W09R2/收口.py) · [紫金楼与实验馆](工程/修订/R3/收边.py) · [湖岸接路](工程/修订/R4/湖岸.py) · [全部七组对照](docs/CHANGES.md)

## 工程导览

- **场景**　[程序化建模入口](制作/make.py)使用本地米制坐标。R4 编辑工程含 84 个独立建筑对象、254 个编号材质和 332 个动作对象。选区之外的山形与远楼主要用于交代空间。
- **摄影**　[控制点](制作/controls.py)和[连续样条](制作/skyway.py)决定航迹与云台。[摄影程序](制作/fullflight.py)和 [GLSL 着色器](制作/gl)计算雨后路面、玻璃、水面反射和快门采样。Blender 用于编辑与检查，直接按 F12 会得到不同的光影。
- **剪辑**　[剪辑表](剪辑/成片/F2/剪辑表.csv)给出段落，[取片表](剪辑/成片/F2/取片表.csv)说明每一段用了哪次摄影。正片有同一机位的侧幅补摄。净片已应用 [AfterRain 曲线](剪辑/成片/F2/AfterRain.cube)，请勿重复套用。
- **声音**　[乐谱生成](制作/flow_score.py)含 18 段乐句，合计 1,728 个起音事件。[拟音](制作/rainsound.py)和[树冠声场](剪辑/后期F1/林梢.py)跟随机位变化。全片没有旁白。
- **验证**　[实测结果与限制](docs/BUILD.md#复验记录) · [附件 SHA-256](SHA256SUMS)。原始摄影分卷、第三方实景参考照片和研究图纸保留在本机。公开版提供校正后的全幅净片与复建所需的几何数据。

## 作者、AI 与许可

项目由 **LILTJAYGOIN** 发起。人确定复原范围、路线、观察顺序、画幅和质量标准，指出实墙残件等问题并完成验收。**OpenAI Codex** 参与建模和程序开发、运镜设计、渲染、剪辑调色、作曲与拟音、试片复查及开源整理。

代码采用 [MIT](LICENSE)。项目可授权的原创影像、模型、音乐和文档采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。第三方素材、字体、地形数据及标识另见[署名和权利说明](CREDITS.md)。
