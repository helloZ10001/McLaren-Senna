# 迈凯伦塞纳 · V8 分组、整车姿态与剖面

[补充发行版](https://github.com/helloZ10001/McLaren-Senna/releases/tag/v1.0.0-components) · [正片放映](https://helloz10001.github.io/McLaren-Senna/#film) · [发行附件校验值](SHA256SUMS.txt) · [文件索引](StudyFiles.json)

## 53 组装配件

[精细版 ZIP · 46 MB](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-components/Senna_V8_Groups_HD.zip) · [轻量版 ZIP · 20 MB](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-components/Senna_V8_Groups_Lite.zip) · [分组 CSV](Groups.csv)

两套文件都在同一个装配坐标系中。曲轴角度为 0°，分解量为零。要一次查看完整模型，请打开 00-V8.glb。要按零件组进行编辑，请一次选中同一套内的 01 至 53 号 GLB 并导入，保留原点与缩放。若同时导入 00 号总成，模型会出现重叠几何。

| 版本 | 独立分组 | 网格 | 三角面 |
| --- | ---: | ---: | ---: |
| HD | 53 | 3,499 | 2,186,797 |
| Lite | 53 | 3,345 | 986,858 |

逐个比对每个分组的几何数据、材质和变换后，使用 Blender 5.2.1 LTS 分别导入完整总成和 53 个分组。两种导入方式得到相同的网格数、三角面数与空间边界。按合集导入时，两个版本均未发现缺少材质槽的网格。零件组名称取自[动力总成分组表](../../Senna/Source/Powertrain/groups.json)。

## 静态姿态

| 用途 | 精细版 | 轻量版 |
| --- | --- | --- |
| 整车、车身截面、轮毂分解、缸体、发动机截面与单个活塞 | [6 份 GLB](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-components/Senna_Poses_HD.zip) | [6 份 GLB](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-components/Senna_Poses_Lite.zip) |
| V8 合装、分解、内部机构、720° 终点与五个分组的独立姿态 | [9 份 GLB](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-components/Senna_Engine_Poses_HD.zip) | [9 份 GLB](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-components/Senna_Engine_Poses_Lite.zip) |

这些 GLB 保留导出时的姿态。可在 asset.extras.sennaPose 中读取控制量。在[文件索引](StudyFiles.json)中可按文件名检索对应参数。需要连续运动时，使用[原生 Blender 工程](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/McLaren_Senna.blend)或[带动画的完整 GLB](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/McLaren_Senna.glb)。

## 从查看器重新导出

[导出脚本](export_units.cjs)使用 Node.js 和 Playwright，通过本地展厅逐组导出。恢复主发行版的模型目录并准备 Playwright 自带的 Chromium。若使用本机浏览器，可把 CHROMIUM_PATH 设置为其可执行文件路径。

~~~sh
node export_units.cjs Senna V8_Groups
~~~

第一个参数指向包含 McLaren_Senna.html、Portable 和 Source 的目录，第二个参数是输出位置。可以在末尾添加 HD 或 Lite 单独选择版本。脚本检查组名、对象归属、重复项和曲轴角度。目标目录中若已有不同的导出文件，脚本会停止并保留已有文件。

## 微距短片字幕

12.8 秒微距预览的中文轨可单独取用，[SRT](Captions/Senna_Prelude_4K.zh-CN.srt) · [WebVTT](Captions/Senna_Prelude_4K.zh-CN.vtt) · [字幕压缩包](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-components/Senna_Macro_Subtitles.zip)。

## 分组索引

点击下表中的部件名可直接进入对应的三维视图。需要保存当前姿态时，请在部件控制面板内选择导出。网页载入轻量版网格。

| 编号 | 文件 | 部件 | 精细版网格 | 轻量版网格 |
| ---: | --- | --- | ---: | ---: |
| 01 | 01-case.glb | [缸体](https://helloz10001.github.io/McLaren-Senna/studio/#unit/case) | 367 | 367 |
| 02 | 02-box.glb | [七速变速箱](https://helloz10001.github.io/McLaren-Senna/studio/#unit/box) | 282 | 274 |
| 03 | 03-tail.glb | [消声器与排气尾管](https://helloz10001.github.io/McLaren-Senna/studio/#unit/tail) | 25 | 25 |
| 04 | 04-plenum.glb | [碳纤维进气箱](https://helloz10001.github.io/McLaren-Senna/studio/#unit/plenum) | 21 | 21 |
| 05 | 05-intake.glb | [进气歧管与水管](https://helloz10001.github.io/McLaren-Senna/studio/#unit/intake) | 42 | 42 |
| 06 | 06-firewall.glb | [后舱隔热板](https://helloz10001.github.io/McLaren-Senna/studio/#unit/firewall) | 8 | 8 |
| 07 | 07-alternator.glb | [发电机](https://helloz10001.github.io/McLaren-Senna/studio/#unit/alternator) | 61 | 49 |
| 08 | 08-belt.glb | [附件皮带与轮系](https://helloz10001.github.io/McLaren-Senna/studio/#unit/belt) | 37 | 34 |
| 09 | 09-sump.glb | [干式油底壳](https://helloz10001.github.io/McLaren-Senna/studio/#unit/sump) | 3 | 3 |
| 10 | 10-pump.glb | [机油回收管与滤网](https://helloz10001.github.io/McLaren-Senna/studio/#unit/pump) | 15 | 15 |
| 11 | 11-ladder.glb | [下座架](https://helloz10001.github.io/McLaren-Senna/studio/#unit/ladder) | 52 | 52 |
| 12 | 12-bearing.glb | [主轴承盖](https://helloz10001.github.io/McLaren-Senna/studio/#unit/bearing) | 80 | 70 |
| 13 | 13-rotor.glb | [曲轴连杆与活塞](https://helloz10001.github.io/McLaren-Senna/studio/#unit/rotor) | 414 | 397 |
| 14 | 14-guards.L.glb | [左隔热罩](https://helloz10001.github.io/McLaren-Senna/studio/#unit/guards.L) | 40 | 40 |
| 15 | 15-turbo.L.glb | [左涡轮增压器](https://helloz10001.github.io/McLaren-Senna/studio/#unit/turbo.L) | 46 | 44 |
| 16 | 16-headers.L.glb | [左排气歧管](https://helloz10001.github.io/McLaren-Senna/studio/#unit/headers.L) | 20 | 20 |
| 17 | 17-charge.L.glb | [左增压管线](https://helloz10001.github.io/McLaren-Senna/studio/#unit/charge.L) | 34 | 34 |
| 18 | 18-air.L.glb | [左进气管与节气门](https://helloz10001.github.io/McLaren-Senna/studio/#unit/air.L) | 44 | 44 |
| 19 | 19-pipes.L.glb | [左排气管与传感器](https://helloz10001.github.io/McLaren-Senna/studio/#unit/pipes.L) | 63 | 63 |
| 20 | 20-mount.L.glb | [左支承臂](https://helloz10001.github.io/McLaren-Senna/studio/#unit/mount.L) | 8 | 8 |
| 21 | 21-fuel.L.glb | [左燃油分配管](https://helloz10001.github.io/McLaren-Senna/studio/#unit/fuel.L) | 19 | 19 |
| 22 | 22-chain.L.glb | [左正时链条与链轮](https://helloz10001.github.io/McLaren-Senna/studio/#unit/chain.L) | 278 | 276 |
| 23 | 23-coils.L.glb | [左点火线圈与线束](https://helloz10001.github.io/McLaren-Senna/studio/#unit/coils.L) | 52 | 52 |
| 24 | 24-cover.L.glb | [左气门室盖](https://helloz10001.github.io/McLaren-Senna/studio/#unit/cover.L) | 30 | 30 |
| 25 | 25-caps.L.glb | [左凸轮轴盖](https://helloz10001.github.io/McLaren-Senna/studio/#unit/caps.L) | 60 | 60 |
| 26 | 26-cams.L.glb | [左进排气凸轮轴](https://helloz10001.github.io/McLaren-Senna/studio/#unit/cams.L) | 46 | 44 |
| 27 | 27-valves.L.glb | [左气门组](https://helloz10001.github.io/McLaren-Senna/studio/#unit/valves.L) | 144 | 128 |
| 28 | 28-plugs.L.glb | [左火花塞](https://helloz10001.github.io/McLaren-Senna/studio/#unit/plugs.L) | 52 | 32 |
| 29 | 29-heads.L.glb | [左气缸盖](https://helloz10001.github.io/McLaren-Senna/studio/#unit/heads.L) | 39 | 39 |
| 30 | 30-nuts.L.glb | [左缸盖锁紧螺母](https://helloz10001.github.io/McLaren-Senna/studio/#unit/nuts.L) | 20 | 20 |
| 31 | 31-seal.L.glb | [左气缸垫](https://helloz10001.github.io/McLaren-Senna/studio/#unit/seal.L) | 1 | 1 |
| 32 | 32-stud.L.glb | [左缸盖螺柱](https://helloz10001.github.io/McLaren-Senna/studio/#unit/stud.L) | 30 | 20 |
| 33 | 33-liners.L.glb | [左缸套](https://helloz10001.github.io/McLaren-Senna/studio/#unit/liners.L) | 20 | 20 |
| 34 | 34-guards.R.glb | [右隔热罩](https://helloz10001.github.io/McLaren-Senna/studio/#unit/guards.R) | 40 | 40 |
| 35 | 35-turbo.R.glb | [右涡轮增压器](https://helloz10001.github.io/McLaren-Senna/studio/#unit/turbo.R) | 46 | 44 |
| 36 | 36-headers.R.glb | [右排气歧管](https://helloz10001.github.io/McLaren-Senna/studio/#unit/headers.R) | 20 | 20 |
| 37 | 37-charge.R.glb | [右增压管线](https://helloz10001.github.io/McLaren-Senna/studio/#unit/charge.R) | 34 | 34 |
| 38 | 38-air.R.glb | [右进气管与节气门](https://helloz10001.github.io/McLaren-Senna/studio/#unit/air.R) | 44 | 44 |
| 39 | 39-pipes.R.glb | [右排气管与传感器](https://helloz10001.github.io/McLaren-Senna/studio/#unit/pipes.R) | 63 | 63 |
| 40 | 40-mount.R.glb | [右支承臂](https://helloz10001.github.io/McLaren-Senna/studio/#unit/mount.R) | 8 | 8 |
| 41 | 41-fuel.R.glb | [右燃油分配管](https://helloz10001.github.io/McLaren-Senna/studio/#unit/fuel.R) | 19 | 19 |
| 42 | 42-chain.R.glb | [右正时链条与链轮](https://helloz10001.github.io/McLaren-Senna/studio/#unit/chain.R) | 278 | 276 |
| 43 | 43-coils.R.glb | [右点火线圈与线束](https://helloz10001.github.io/McLaren-Senna/studio/#unit/coils.R) | 52 | 52 |
| 44 | 44-cover.R.glb | [右气门室盖](https://helloz10001.github.io/McLaren-Senna/studio/#unit/cover.R) | 30 | 30 |
| 45 | 45-caps.R.glb | [右凸轮轴盖](https://helloz10001.github.io/McLaren-Senna/studio/#unit/caps.R) | 60 | 60 |
| 46 | 46-cams.R.glb | [右进排气凸轮轴](https://helloz10001.github.io/McLaren-Senna/studio/#unit/cams.R) | 46 | 44 |
| 47 | 47-valves.R.glb | [右气门组](https://helloz10001.github.io/McLaren-Senna/studio/#unit/valves.R) | 144 | 128 |
| 48 | 48-plugs.R.glb | [右火花塞](https://helloz10001.github.io/McLaren-Senna/studio/#unit/plugs.R) | 52 | 32 |
| 49 | 49-heads.R.glb | [右气缸盖](https://helloz10001.github.io/McLaren-Senna/studio/#unit/heads.R) | 39 | 39 |
| 50 | 50-nuts.R.glb | [右缸盖锁紧螺母](https://helloz10001.github.io/McLaren-Senna/studio/#unit/nuts.R) | 20 | 20 |
| 51 | 51-seal.R.glb | [右气缸垫](https://helloz10001.github.io/McLaren-Senna/studio/#unit/seal.R) | 1 | 1 |
| 52 | 52-stud.R.glb | [右缸盖螺柱](https://helloz10001.github.io/McLaren-Senna/studio/#unit/stud.R) | 30 | 20 |
| 53 | 53-liners.R.glb | [右缸套](https://helloz10001.github.io/McLaren-Senna/studio/#unit/liners.R) | 20 | 20 |

## 校验与使用

每个 ZIP 均可单独解压。SHA256SUMS.txt 对应本页列出的附件，StudyFiles.json 列出每个归档内的文件、长度和校验值。主发行版的 download.py 只下载主发行版文件。这里的内容可按需另取。
