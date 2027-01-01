# 深澜 · PELAGIA

一款以水下摄影为主的单人探索游戏。下潜到白沙小径，跟住一条蓝倒吊，再抬头看蝠鲼从海面下游过。整片虚构海域连接着 18 处潜点。你可以在 400 个图鉴条目和 45 项考察里挑一个拍摄目标，也可以关掉界面，顺着鱼群慢慢游。

[下载 Windows 便携版](https://github.com/user-ShuYun/Pelagia/releases/download/v1.3.0/Pelagia-Windows-x64.zip) · [下载可编辑工程](https://github.com/user-ShuYun/Pelagia/releases/download/v1.3.0/Pelagia-Godot-4.5.zip) · [75 秒实机演示](https://github.com/user-ShuYun/Pelagia/releases/download/v1.3.0/Pelagia-Dive.mp4) · [版本与校验值](https://github.com/user-ShuYun/Pelagia/releases/tag/v1.3.0)

![从琉光浅礁出发](docs/sea-01.png)

## 开始潜水

解压便携版，保持 exe 和同名 pck 在同一目录，打开 `Pelagia.exe`。程序面向 Windows x64，使用 Godot 4.5.1 Forward+ 和 Vulkan，未做商业签名。按 F1 查看控制，按 Esc 调画质。第一张照片可以从跟拍开始。

1. 按 E 追踪目标，按住 Q 跟随。
2. 按住鼠标右键，用滚轮构图。鱼名出现在准星时单击左键拍照。
3. 按 P 回看照片，或按 M 换潜点。想看一段无人打扰的海底旅程，按 O 自动巡游，按 H 隐藏界面。

| 动作 | 键鼠 | 标准 Xbox 布局 |
| --- | --- | --- |
| 游动、观察 | WASD、鼠标 | 左右摇杆 |
| 上浮、下潜、加速 | 空格、Ctrl、Shift | RB、LB、按下左摇杆 |
| 声呐、探灯 | R、F | A、B |
| 海图、图鉴、考察、相册 | M、J、L、P | 方向键左、方向键右、Y、View |
| 时间、巡游、隐藏界面 | T、O、H | 方向键上、方向键下、LT + B |

[完整操作说明](Windows/开始潜水.txt) · [原版测试记录](Windows/验证记录.txt) · [开发笔记](notes.md)

## 从源码运行

**Windows 和可编辑压缩包**保留 1.3 原发布版。可编辑包解压后，用 Godot 4.5.1 打开 `Pelagia/game/project.godot`，等待素材导入完成，再按 F5。

**主分支**包含发布后的巡游路线实验。它新增 `game/scripts/tour.gd`，并改动了 `main.gd` 和 `fauna.gd`。主分支的最新代码与已发行的 Windows 可执行文件存在版本差异。下列步骤适合希望继续开发的人。

```sh
git clone https://github.com/user-ShuYun/Pelagia.git
cd Pelagia
python tools/restore_assets.py
python tools/restore_assets.py --check
```

Python 3.9 以上即可执行恢复脚本，无需安装其他包。首次运行从本仓库的发行页获取可编辑压缩包，验证归档和 1,904 项生成资源的 SHA-256，仅补齐缺失素材。发现本机改动时会停止。已有压缩包时可离线运行 `python tools/restore_assets.py "压缩包所在路径/Pelagia-Godot-4.5.zip"`。

资源就绪后在 Godot 4.5.1 打开 `game/project.godot`。Windows 的存档与相册位于 `%APPDATA%\Pelagia`，编辑器与独立版默认共用这个目录。建议先备份自己的存档。

| 目录 | 用途 |
| --- | --- |
| [game/scripts](game/scripts) | 镜头、游动、鱼群、摄影、任务、图鉴与交互测试 |
| [game/gfx](game/gfx) | 水体、焦散、能见度、鱼体动画与材质着色器 |
| [source](source) | 生成海床和生物、烘焙模型、声音合成及打包工具 |
| [tools](tools) | 资源清单和完整性核验 |
| [Windows](Windows) | 操作手册、1.3 测试记录和第三方许可 |

如需研究建模过程，另取 [原始开放素材和实机画廊](https://github.com/user-ShuYun/Pelagia/releases/download/v1.3.0/Pelagia-Art-Sources.zip)。解压后将其中的 `Pelagia/source` 合并到工程的 `source`。这些工具按原制作环境整理，部分依赖 NumPy、SciPy、Pillow、fast-simplification、FFmpeg 或本地剪辑工具。正常运行无需安装。影片逐帧录制、旧版本构建缓存和本机依赖环境没有打包。

![银潮风暴](docs/sea-11.png)

| 漂光水母海 | 蓝紫海葵 |
| --- | --- |
| ![水母](docs/sea-12.png) | ![海葵和小丑鱼](docs/sea-30.png) |

## 授权

原创程序、着色器与工具采用 [MIT 许可](LICENSE)。第三方模型、纹理、引擎与随附组件沿用各自的许可。请查看 [逐项素材来源及许可](Windows/来源与许可.txt)、[Godot 许可](Windows/Godot-license.txt)、[引擎组件清单](Windows/Godot-third-party.txt)、[Fish Kit](Windows/Fish-Kit-license.txt) 和 [World Fish](Windows/World-Fish-license.txt)。截图、影片、声音和美术素材的使用范围以对应权利人与随附说明为准。

游戏以观察体验为主，生物分布、声音与潜水条件经过艺术处理，不适合作为实际潜水或生物鉴定的依据。

