# 从源码重建 McLaren Senna

所有几何均由本目录中的 Python 脚本在 Blender 后台构造。浏览、改色、摆姿或渲染成品时，可以直接打开上一级的 `McLaren_Senna.blend`。HTML 展厅已经打包，双击即可独立运行。

## 环境与约定

- 成品使用 Blender 5.2.1 LTS 生成，依赖 Blender 自带的 Python、NumPy、BMesh 和 Cycles。保留所有脚本的文件名和相对路径。
- 下方 PowerShell 命令都在本文件所在的 `Source` 目录运行，统一写到新目录 `../Rebuild`。若本机 Blender 所在位置不同，请调整第一行。
- `build.py` 会在后台进程中建立空白场景，重复运行会覆盖输出目录里的同名成品。它拒绝在交互窗口里启动。建议保留自己编辑过的文件副本。
- 构造脚本以毫米为单位，车鼻处 X 为 0，车尾方向为正。Y 正向为车辆右侧，Z 为离地高度。转换到 Blender 时纵向原点移动到全长中点，比例换算为米。GLB 导出时改为 Y 朝上。
- 查看 `studio.py` 内的 `camera(...)` 定义可找到所有机位。脚本通过 `build.py` 的 `run()` 在同一执行环境中依次装配。请从入口运行，无需逐个执行模块。

## 生成模型

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $blender -b --factory-startup --python-exit-code 1 -P build.py -- --out ../Rebuild --save --glb --occlusion --look graphite
```

`--save` 写入完整的 Blender 工程。加上 `--glb` 可同时输出带分件、枢轴、关键帧和嵌入纹理的 GLB。可选的 `--occlusion` 在导出时烘焙接触阴影，耗时较长。为快速查看造型，可单独使用下面的试片命令。

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P build.py -- --out ../Rebuild/Proof --draft --views Hero,Side,Rear,Open --res 1200 --spp 12 --look graphite
```

## 高清静帧

去掉 `--draft` 和 `--lite` 就会生成最高几何精度。多个视角可以共享一次几何构造。输出宽度由 `--res` 指定，高度随镜头画幅变化。采样上限由 `--spp` 指定。加 `--cpu` 可改用处理器渲染。

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P build.py -- --out ../Rebuild/Views --views Hero,Rear,Open,Race,Speed,Elevated --res 4608 --spp 128 --look graphite
& $blender -b --factory-startup --python-exit-code 1 -P build.py -- --out ../Rebuild/Studies --views Front,Side,Tail,Plan,Under,Exploded,Cell,RCC,Crank --res 3200 --spp 64 --look silver
```

| 参数 | 用法 |
| --- | --- |
| `--paint` | `mira` 炽橙、`kyanos` 远海蓝、`pure` 珍珠白、`victory` 钛银、`onyx` 曜石黑、`lime` 柠檬黄绿 |
| `--look` | 可用 `graphite`、`silver`、`midnight`、`studio`、`tech` 等布光 |
| `--pose 1` | 两门打开。常规拍摄省略即可，`Open` 镜头自动开门 |
| `--views` | 机位名以英文逗号分隔，中间不要加空格。区分大小写 |
| `--lite` | 降低细分并合并同材质部件，适合展厅。省略时保留细分与层级 |
| `--web-roll` | 随 `--glb` 使用。省略 `--lite` 得到完整展厅。轮胎以自由半径写出，接地变形交给展厅计算 |

## 离线展厅

先生成展厅用 GLB 再打包。第一条命令生成完整几何，最后两条命令为轻量版。打包使用 Node.js 20 或以上，随包版本采用 Three.js 0.180.0、esbuild 0.27.7。安装这些开发依赖时需要联网。打包后的 HTML 内含模型、贴图、样式、渲染程序和 Three.js 许可，可以单独复制。

```powershell
& $blender -b --factory-startup --python-exit-code 1 -P build.py -- --out ../Rebuild --glb --web-roll --occlusion --look graphite
npm install --prefix ./Viewer
node ./Viewer/bundle.cjs ../Rebuild/Senna_web.glb ../Rebuild/McLaren_Senna.html
& $blender -b --factory-startup --python-exit-code 1 -P build.py -- --out ../Rebuild/Portable --lite --glb --web-roll --occlusion --look graphite
node ./Viewer/bundle.cjs ../Rebuild/Portable/Senna_web.glb ../Rebuild/Portable/McLaren_Senna.html
```

请给打包器传入上一步的 `Senna_web.glb`。展厅按照模型中的语义分组、接地参数和运动节点名称查找部件。若修改枢轴名称或拆分逻辑，请同时更新 `Viewer/showroom.js`。

## 脚本索引

| 模块 | 职责 |
| --- | --- |
| `geo`、`fairing`、`marks` | 分件、曲面、样条与标志轮廓 |
| `nose`、`flanks`、`canopy`、`rear`、`deck`、`wing`、`service` | 车体、灯具、舱盖、透明件和翼面 |
| `cabin`、`instruments` | 内饰、座椅、按键、仪表与屏幕图形 |
| `wheels`、`forging`、`ccmr`、`contact` | 轮胎、轮圈、制动器与轮胎接地 |
| `mechanical`、`monocage`、`carriers`、`rcc_detail` | 底盘、碳纤维单体壳、前后架和悬架 |
| `bay_detail`、`powertrain`、`timing`、`block` | 动力总成、曲柄连杆、配气与正时传动 |
| `control`、`assembly`、`suspension`、`finish_controls` | 主控、分解路径、底盘运动、车灯与配色 |
| `materials`、`lights`、`studio`、`presentation`、`finish` | 程序材质、灯光、摄影棚、共享场景与存盘 |
| `exchange`、`occlusion` | glTF 二进制导出与顶点遮蔽 |
| `movie` | 用成品工程及独立的摄影机轨迹逐帧拍摄 |
| `Viewer/contact.js` | 每次滚动时重新计算轮胎接地与法线 |
| `Viewer/picking.js`、`Viewer/bench.js` | 按三角面识别分件，在独立场景里查看选中件 |
| `Viewer/pose.js`、`apply_pose` | 导出独立分件、保留侧剖切网格或整车姿态，把控制值读回新工程 |
| `line.cjs`、`sheets` | 输出 SVG 及 A1 矢量图纸 |
| `album` | 用自行渲染的 60 张静帧排版中文图集 |
| `Powertrain/layout`、`Powertrain/groups.json` | 根据对象名、原装配和空间位置生成 53 组分解定义 |
| `Powertrain/native`、`Powertrain/portable` | 构建单独的 V8 工程和 GLB，保留组内运动 |
| `Powertrain/check`、`Powertrain/plates.cjs`、`Powertrain/catalog` | 核对 V8 运动并生成分件图纸 |
| `Viewer/powertrain.js` | 分离共享批次中的不同组，提供分组浏览与导出 |
| `inventory` | 核对两种交付格式，导出对象名、三角面数和空间位置 |

## 核验模型和导出清单

请使用同一轮构建的原生文件和完整 GLB。脚本会检查两个文件中的对象名称、静止和开门外廓、驱动有效性以及每个分件的网格。它按静止时的世界坐标导出包围盒。检查完成后进程退出，原始工程保持不变。

```powershell
& $blender -b --disable-autoexec ../Rebuild/McLaren_Senna.blend --python-exit-code 1 -P inventory.py -- --glb ../Rebuild/McLaren_Senna.glb --out ../Rebuild/Parts.csv
```

## 把展厅姿态读回 Blender

在展厅中导出一份静态 GLB，复制到 Source 目录，以下例的 `my-pose.glb` 作为文件名。即使只导出一件零件，文件也包含当前整车的手动控制值。执行命令可获得一个仍可编辑的副本。

```powershell
& $blender -b --disable-autoexec ../McLaren_Senna.blend --python-exit-code 1 -P apply_pose.py -- --from ./my-pose.glb --out ../Rebuild/My_Pose.blend
```

脚本只读取本展厅生成的 GLB 文件头中的控制值，保留模型原来的分件、材质、场景和驱动。它关闭 `Demo`，恢复车漆选项、灯光、车门、轮胎滚动距离、转向、车高、翼片、仪表、检修盖、曲轴角和分解程度。切面、取景、单独显示和展厅照明留在展厅。若要使用已经切好的几何，直接导入导出的 GLB。姿态与完整模型对应，轻量版和关键帧插值可能存在细小差异。

## 重建 V8 独立工程

以下命令使用交付目录里的整车模型和清单。若已重建整车，请将前三条命令中的输入路径改为同一轮输出。Blender 脚本只在后台的临时会话中精简场景，要求给定新的目标文件名。GLB 脚本使用 Python 3 和 NumPy，沿用整车 GLB 的各分件顶点、三角面、材质和原始曲轴运动。

```powershell
python Powertrain/layout.py --parts ../Parts.csv --out ../Rebuild/groups.json
& $blender -b --disable-autoexec ../McLaren_Senna.blend --python-exit-code 1 -P Powertrain/native.py -- --groups ../Rebuild/groups.json --out ../Rebuild/Senna_V8.blend
python Powertrain/portable.py ../McLaren_Senna.glb ../Rebuild/Senna_V8.glb --groups ../Rebuild/groups.json
& $blender -b --disable-autoexec ../Rebuild/Senna_V8.blend --python-exit-code 1 -P Powertrain/check.py -- ../Rebuild/Senna_V8.glb --frames all
```

最后一步逐帧对照两种格式中每一件的世界坐标包围盒，包含第 577 帧的循环终点。省略 `--frames all` 则只检查一组代表帧。两条正时链各有 116 节，曲轴每转两圈，链条前进 32 个节距。转换脚本会沿下一段轨迹接续每个链销的位置。

要从展厅的 V8 视图恢复姿态，可在下列命令中将 `my-v8.glb` 换成导出文件。生成的新副本处于手动模式。

```powershell
& $blender -b --disable-autoexec ../Powertrain/Senna_V8.blend --python-exit-code 1 -P apply_pose.py -- --from ./my-v8.glb --out ../Rebuild/V8_Pose.blend
```

### V8 分组图纸

```powershell
node line.cjs ../Powertrain/Senna_V8.glb ../Rebuild/V8_Lines powertrain
python Powertrain/catalog.py ../Rebuild/V8_Lines ../Rebuild/Senna_V8.pdf
```

输出包括 55 份 SVG 视图与两份用于定位标注的可见性索引。PDF 的线稿与文字均为矢量。若自行修改分组，先用 `Powertrain/layout.py` 更新 `Powertrain/groups.json`，再重建两个展厅、两个 V8 模型以及图纸。保留数据库里的分组与对象名，编号顺序与图纸索引对应。

## 重建矢量图纸

`line.cjs` 在 Node.js 中读取完整 GLB，按各视图的观察方向投影网格，再用深度缓冲判断遮挡，输出轮廓、折线、玻璃后的线条和剖切线。默认一次生成 21 个视图。加第三个参数如 `Side,Section` 可选图，第四个参数为可见性采样密度，省略则按各自预设。使用 `probe` 作为第四个参数可检查取景范围。

```powershell
node line.cjs ../McLaren_Senna.glb ../Rebuild/Drawings
python sheets.py ../Rebuild/Drawings ../Rebuild/Drawings/Senna_P15.pdf
```

第一步只依赖 Node.js。第二步使用 Python 3、ReportLab 4 和本地的等线、Arial、Arial Narrow、Consolas 字体。字体目录默认取 Windows 的 Fonts，可通过 `--fonts` 设置。PDF 的视图比例及标注针对随附车型，若改尺寸，请同步校对 `sheets.py` 的标注。

## 渲染影片

整片由 15 个连续镜头组成。相机轨迹、车身关节和发动机在每一帧重新求值。下列命令按 8 组镜头顺序渲染，便于在内存有限的机器上释放场景缓存。输出从 `00000.png` 到 `01163.png`。渲染器会跳过同一目录中尺寸正确且已写完的帧。改变轨迹、灯光或采样时，请使用新目录，或在明确要重拍时加 `--replace`。

```powershell
$groups = @(
    'Approach,Dihedral',
    'Pilot,Display',
    'Wheel',
    'Disc,Suspension',
    'TwinTurbo,ValveTrain',
    'Bores,CylinderHead',
    'Disassembly,Assembly',
    'Airbrake,Profile'
)
foreach ($shots in $groups) {
    & $blender -b --disable-autoexec ../McLaren_Senna.blend --python-exit-code 1 -P movie.py -- --out ../Rebuild/Frames --width 3840 --spp 48 --fps 24 --oidn --shots $shots
    if ($LASTEXITCODE -ne 0) { throw "Render failed for $shots" }
}
ffmpeg -threads 6 -filter_threads 6 -framerate 24 -i ../Rebuild/Frames/%05d.png -f ffmetadata -i Chapters.ffmeta -map 0:v:0 -map_metadata 1 -map_chapters 1 -an -vf "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p" -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -crf 15 -preset slow -profile:v high -level:v 5.1 -movflags +faststart -force_key_frames chapters -threads:v 12 ../Rebuild/McLaren_Senna.mp4
```

这次渲染的 1,164 张 4K 中间帧共占约 9.1 GiB。重建前请把这部分计入磁盘用量。不同的采样、分辨率和画面内容会改变文件大小。

中文章节时间保存在 `Chapters.ffmeta`。上面的命令在每个章节起点插入关键帧，方便拖动和选章。改变镜头时长或帧率时请同步调整章节表。快速预览可以使用 `--width 960 --spp 6 --frames checks`。也可单独给出帧号或闭区间，如 `--frames 0,144,606-616`。显存不足时可减小 `--tile`，加 `--cpu-denoise` 切到处理器降噪或用 `--cpu` 完全改用处理器。影片编码需另备支持 libx264 的 FFmpeg。

## 随附静帧拍摄参数

每行对应一次 `build.py`。目录用于 `--out`，镜头列用于 `--views`，其余参数按表头传入即可。颜色和布光可任意组合。

| 目录 | 镜头 | 宽度 --res | 采样上限 --spp | 布光 --look | 涂装 --paint |
| --- | --- | ---: | ---: | --- | --- |
| Views | `Hero,Rear` | 7680 | 160 | graphite | mira |
| Views | `Open,Speed,Elevated,Race` | 4608 | 128 | graphite | mira |
| Views | `Exploded` | 7680 | 112 | silver | mira |
| Views | `ExplodedRear,AssemblyPlan` | 4608 | 96 | silver | mira |
| Orthographic | `Side,Lowered,Right,Front,Tail,Plan,Under` | 3840 | 76 | silver | mira |
| Detail | `Cockpit,Pilot,Track,Tablet,Seat,Console,Shifter` | 2880 | 72 | graphite | mira |
| Detail | `Wheel,Lock,RearWheel,Lamp,Fender,Door,Brake,Signature,Tips,FrontService,Fuel,Oil,Coolant` | 2800 | 72 | graphite | mira |
| Detail | `Chassis,Cell,Running,RCC,FrontBrake,Engine,Plenum` | 3000 | 76 | silver | mira |
| Detail | `Monobloc,Crank,Chains,ChainMacro,Rod,Block,Bores,Liner,Caps,Head,Valves,Plug` | 3000 | 80 | graphite | mira |
| Colours | `Beauty` | 3840 | 88 | graphite | kyanos |
| Colours | `TrackRear` | 3840 | 88 | graphite | pure |
| Colours | `Opposite` | 3840 | 88 | silver | onyx |
| Colours | `Profile` | 3840 | 88 | midnight | victory |
| Colours | `Flyby` | 3840 | 88 | graphite | lime |


## 图集排版

按上表将静帧输出到 `../Rebuild` 的对应子目录后，可用 `album.py` 重建中文图集。脚本使用 Pillow 读取尺寸，调用 FFmpeg 生成嵌入图集所需的 JPEG，再用 ReportLab 排版。它使用和矢量图纸相同的本地字体目录。可用 `--ffmpeg` 指定程序位置。没有传入 `--cache` 时，转换用的临时图片会在退出时清理。

```powershell
python album.py ../Rebuild ../Rebuild/McLaren_Senna.pdf
```

