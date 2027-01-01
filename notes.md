# 深澜 · PELAGIA 开发说明

[操作手册](Windows/开始潜水.txt)　[来源与许可](Windows/来源与许可.txt)

## 工程入口

可编辑工程包包含 `game`、许可清单和操作说明。解压后可直接导入，首次导入会在工程内重建资源缓存。离线生成工具、制作中间文件、完整验证目录、Windows 运行程序和影片工程保留在原工作区。下文涉及这些文件的步骤适用于完整工作区。

使用 Godot 4.5.1 打开 `game/project.godot`，等待首次导入完成后按 F5。选择 Forward+ 和 Vulkan，确保显卡驱动支持当前渲染路径。默认主场景是 `game/main.tscn`，运行时生成水体、海底、生物和界面。编辑器内初始节点树较短，运行后可以在远程场景树中查看完整结构。

已生成的运行素材在 `game/assets` 目录，常规修改玩法和着色器只需 Godot。系统字体支持中文。Windows 版放在 `Windows`，用户存档由 Godot 存在 `%APPDATA%\Pelagia`。从编辑器运行正常游戏会读写同一个存档。

## 代码和数据

| 位置 | 主要职责 |
| --- | --- |
| `game/scripts/main.gd` | 启动、镜头、移动、自动巡游、声呐、拍照、菜单和测试入口 |
| `game/scripts/pad.gd` | 标准布局手柄、径向死区、分段扳机阈值、菜单重复和掉线处理 |
| `game/scripts/hud.gd` | 画面提示、图鉴和 3D 预览、海图、任务、相册、系统设置 |
| `game/scripts/survey.gd` | 潜点表、考察目标、照片评分与本机存档恢复 |
| `game/scripts/sea.gd` 与 `game/gfx` | 太阳、潮汐、动态焦散、深度消光、体积光、镜头与材质 |
| `game/scripts/fauna.gd` | 物种表、鱼群实例、队形和避让、局部光束遮蔽、摄影判定 |
| `game/scripts/reef.gd` | 海床地形、礁群、分块加载、碰撞和物体放置 |
| `wreck.gd`、`thermal.gd`、`stations.gd` | 沉船、热泉、鲸骨与观测站 |
| `audio.gd`、`exhale.gd`、`wake.gd` | 环境声、鲸豚声源、呼吸气泡和夜间发光扰动 |
| `game/assets/species.json` | 400 个条目的数据，顺序对应图鉴编号 |
| `game/assets/ocean/routes.json` | 3,406 条鱼群或独游个体的活动路线 |
| `game/scripts/highlights.gd`、`source/film.py` | 演示的游戏内镜头和后期处理，成片工程在 `film/cut3` |

世界以米为单位。海面在 Y 等于 0 的平面上，正 X 指东，负 Z 指北。潜游边界约为正负 718 米。进入远海时连续采样分块高度，生物根据距离调整更新频率。浅海随水深衰减红光，深海通过探灯和自发光材质显示轮廓。水中移动阴影将附近大型生物简化成投影椭球，计算视线在遮蔽区间内的光衰减。精细和极致最多计算四个主要遮挡体。直接光照仍使用场景阴影贴图。

海面在近距离有第二个反射视口，使用共享的三维场景和单独的镜头。表面着色器用波纹法线重新投影采样，`return_path.gdshader` 按场景深度计算倒影回程中的光衰减。精细和极致启用反射，远离水面或向下看时暂停渲染。

17 个小丑鱼群在 `game/assets/ocean/hosts.json` 中关联海葵。每株海葵只处理同一群的局部触手交互。若重排鱼群，需要从完整工作区运行 `python .\source\hosts.py place` 更新宿主索引和岩面位置。重建触手先运行 `python .\source\hosts.py shape`，再用 `bake.gd` 烘焙 `nursery_` 前缀的模型。

## 内容制作

- `source` 保存离线建模、地形、贴图与音频脚本。外部素材及分发许可见 Windows 目录的清单。开发用原始下载和 Python 依赖不属于游戏发行文件。
- `meshlib.py` 将顶点、法线、纹理坐标、顶点色、绑定数据和顺时针索引写入 `build/meshes/*.pm`。`bake.gd` 读入这些中间模型，生成多级细节并保存 Godot 资源。模型朝向正 X，Y 轴向上。鱼体弯曲和鳍摆使用网格属性及着色器参数。
- `current.py` 整合图鉴文本、原始模型映射、专题生物清单和鱼群分布。若要加物种，先准备模型与材质，再登记稳定的 key，并检查路线及图鉴顺序。存档通过 key 关联照片和进度。新条目应追加到现有顺序的末尾。
- `ocean/breakers.res` 是焦散纹理数组。重建该资源需用实际渲染设备运行 `source/pack_sea.gd`。普通导出可沿用已生成的数组。
- `source/soundscape.py` 与 `source/hydrophone.py` 合成环境、配乐和鲸豚等声音。原始波形、合成效果及游戏内定位旨在表现距离和情绪，不能作为生物声学样本。

## 本地验证和导出

以下 PowerShell 示例从本文件所在目录运行。若迁移工程，请将第一行改为本机 Godot 控制台程序路径。路径中有中文或空格时保持引号。

```powershell
$godot = (Resolve-Path -LiteralPath '..\tools\Godot_v4.5.1-stable_win64_console.exe').Path
& $godot --headless --path '.\game' --import
& $godot --path '.\game' --audio-driver Dummy --disable-vsync -- test intro prefix=dev_
& $godot --path '.\game' --audio-driver Dummy --disable-vsync -- field
& $godot --path '.\game' --resolution 1920x1080 -- capture=A,J,K,guide prefix=dev_ quality=2 motion=1 frames=32
```

- `test` 会进入隔离档案，执行交互、相册、菜单、模型、碰撞、控件和存档测试。成功时最后一行包含 `checks 0 failures`。
- `field` 使用多组目标位置和实际取景判定查找全部生物。它会检查视线、场景遮挡和运动位置，记录未找到的项。该流程不会为全部条目写入 PNG。
- `capture` 输出到同级 `checks` 目录。潜点代码顺序是 A、B、C、D、E、F、G、I、H、J、K、L、M、N、O、P、Q、R。画质参数为 0、1、2。可附加 `gamepad=1` 查看手柄提示。用 `capture=host0,host1` 检查海葵近摄。
- `source/pack_filter.py` 根据物种清单过滤未用模型和贴图。Windows 预设会保留 JSON 和自定义二进制数据。已准备好对应的导出模板时，下面的命令可在 `build` 生成独立测试资源包。

```powershell
$env:PYTHONUTF8 = '1'
$env:PYTHONPATH = '.\source\pylibs;.\source'
python .\source\pack_filter.py
$pack = Join-Path (Get-Location) 'build\Pelagia.pck'
& $godot --headless --path '.\game' --export-pack Windows $pack
```

将新包与同名的 Windows x64 运行程序配对，在单独的目录运行验收。检查 `checks/retail_acceptance.log` 和 `checks/retail_field.log` 与本次构建对应，再运行 `source/package.py`。它读取 Windows 目录，生成许可清单及验收结果，并对便携包逐个文件核对 CRC 和 SHA-256。已验证的压缩包校验和位于 `Pelagia-Windows-x64.zip.sha256`。

## 当前限制

仅验证了单机 Windows x64 的一套图形配置和模拟手柄输入。光束遮蔽、骨骼、尾鳍摆动和水下碰撞有近似处理。部分生物可能短暂互相穿过，摄影评分受视角和遮挡影响。音效基于合成，场景、游速和物种分布以探索体验为先。
