# 迈凯伦塞纳 · 影片工程

> [在线展厅](https://helloz10001.github.io/McLaren-Senna/) · [分组下载与校验](../Download/README.md) · [全部发行附件](https://github.com/helloZ10001/McLaren-Senna/releases/tag/v1.0.0)
>
> 网页版的图片链接使用预览图。原图、视频与配套媒体按目录保存在发行附件中。以下本地路径适用于恢复后的工程。

**3840 × 2160　·　30 fps　·　108 秒　·　SDR BT.709　·　48 kHz 立体声**

第一帧从正时链轮开始。环绕整车后，两侧车门向外、向上旋开。镜头依次来到座舱、轮组、车身纵剖与双涡轮 V8。动力总成的 53 组部件先拆开再复位。车身重新合拢，最后一段在赛道上完成。

[逐镜索引](Senna_Shots.html) · [镜头表](Senna_Shots.csv) · [剪辑工程](Project/Senna_Edit.blend) · [SRT 字幕](Subtitles/Senna.zh-CN.srt) · [WebVTT 字幕](Subtitles/Senna.zh-CN.vtt)

## 先选用途

| 用途 | 打开的文件 | 说明 |
| --- | --- | --- |
| 看正片 | [Senna_4K.mp4](../Download/README.md#迈凯伦母版与渲染序列) | 高码率母版，平均视频码率 171.79 Mb/s。含 10 个章节和可关闭的中文字幕 |
| 看微距和整车入画 | [12.8 秒预览](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Previews.zip) | 正时链轮、翼端板、日行灯和车头 |
| 看车身曲面 | [18 秒环绕](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Previews.zip) | 无字画面，适合检查车漆高光与曲面衔接 |
| 修改剪辑 | [Senna_Edit.blend](Project/Senna_Edit.blend) | 打开前先还原完整剪辑组，保持 Project 下的相对路径 |
| 修改三维镜头 | [Scenes](Project/Scenes) | 29 个独立场景及相机数据，按镜头表中的英文代号命名 |
| 取用剧照 | [海报](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Stills.zip) 和 [Stills](../Gallery/README.md) | 原尺寸 PNG 文件 |

完整恢复请在发行页下载 download.py，运行 **python download.py --group all**。常规剪辑只需 **--group edit**。母版另用 **--group master** 下载并校验合并。原始无损图序列在独立的素材发行版中。

## 时间线

| 起点 | 章节 | 观察重点 |
| --- | --- | --- |
| 00:00.0 | 从链轮到灯光 | 链节、尾翼端板、日行灯 |
| 00:09.6 | 环绕整车 | 珍珠漆、碳纤维和连续高光 |
| 00:27.6 | 进入座舱 | 车门、座椅、翻转仪表 |
| 00:35.0 | 轮组与悬架 | 轮胎、轮圈、制动盘和悬架 |
| 00:49.6 | 车身纵剖 | 切面与实体的交线 |
| 00:54.6 | V8 内部 | 正时传动、配气、缸盖与缸体 |
| 01:09.0 | 动力总成分解与复位 | 53 组部件的分离和回装 |
| 01:21.0 | 整车装配 | 主总成拆分、合拢及尾翼运动 |
| 01:28.4 | 驶上赛道 | 动态跟拍、侧向经过 |
| 01:42.0 | 尾声 | 整车定镜 |

剪辑工程使用 Blender 5.2。按 Shift + 左方向键回到第一帧，空格播放。时间线上共 85 个片段。播放吃力时可以为画面生成代理，导出时使用原始分辨率。

- 通道 1 至 4 分别为配乐、机构、环境和赛道。四路 24 位 WAV 已对齐，保持音量为 1。Audio/Master.wav 供整体试听，避免与四路分轨同时叠加。
- 通道 6 有 29 段已调色的 4∶4∶4 画面。通道 7 有 17 段带透明度的图形、剖切交线与技术标注。
- 通道 8 有 35 条可编辑字幕，默认关闭。开启后文字会烧录进画面。独立字幕和播放器字幕可单独开关。
- 镜头表和 Blender 的帧号从 1 起算，脚本时间轴与镜内数组从 0 起算。每个镜头的英文代号在场景、画面和说明中保持一致。

## 重建

建议保留一份原始下载，在副本的 Senna_Film 目录执行命令。重建使用 Blender 5.2.1、Python 3.12、Node.js 24、FFmpeg 和 ffprobe。FFmpeg 需要支持 libx264、AAC 和 qtrle。可以通过 BLENDER、FFMPEG 和 FFPROBE 指定程序路径。部分标注使用微软雅黑、Segoe UI 与 Bahnschrift，换用其他字体后请检查行宽和基线。

~~~sh
python -m pip install -r Source/requirements.txt
npm install --prefix Source
python Source/build.py check
~~~

| 目标 | 命令 |
| --- | --- |
| 从中间片重做字幕、图形和输出 | python Source/build.py reedit --work ../Senna_Work |
| 重混四路声音 | python Source/build.py audio |
| 重做选定的三维镜头 | python Source/build.py render --shots Rim,Section --work ../Senna_Work --replace |
| 重新生成独立三维工程 | python Source/build.py bake --shots Rim |
| 重新计算剖切交线 | python Source/build.py contours --shots Section,Window |
| 生成相应的透明图层 | python Source/build.py graphics --shots Section,Window --replace |
| 重新生成剪辑工程 | python Source/build.py edit |
| 生成逐镜索引与预览图 | python Source/build.py guide --work ../Senna_Work |
| 逐帧检查相机和驱动 | python Source/build.py verify-scenes --every |
| 检查成片、声音、切面和接镜 | python Source/build.py qc |

reedit 将新片写为 Senna_Reedit_4K.mp4。它会再次编码中间片。修改片段长度时，请同时调整 Source/timeline.json、Source/captions.json 和混音时间。四份调色 LUT、取景数据、零件表和截面交线存放在 Source/Data。

### 用原始渲染帧复核母版

从 v1.0.0-frames 素材发行版下载 restore_frames.py。下例假设把脚本放在 Senna_Film 的上一级。只复核个别镜头时可将第一行的 --group all 换成 --shot Link，第二行末尾追加 --shots Link。第三行需要所有镜头。

~~~sh
python ../restore_frames.py --group all --dest ../Senna_Work
python Source/build.py check-frames --work ../Senna_Work --original ../Senna_Work/original
python Source/build.py compression --work ../Senna_Work --original ../Senna_Work/original
~~~

素材包含 1,164 张沿用原始编号的图像与 2,076 张按镜头编号的图像。后者还包含相机、投影锚点和两组截面的逐帧数据。文件夹名称分别为 original 和 master。原始画面尚未套用影片调色与技术图层。

## 质量记录

[网页画质与浏览器测试](Source/BrowserChecks/README.md) · [网页各档画质](Quality/StreamMetrics.json)

- [编码与时长](Quality/Senna_4K.json) · [逐镜压缩检验](Quality/Compression/Report.md) · [声音同步](Quality/AudioSync.json) · [接镜连续性](Quality/Joins.json)
- [工程回读](Quality/Projects.json) · [镜头轨迹](Quality/Scenes.json) · [动力总成取景](Quality/Framing.json) · [渲染帧校验](Quality/Sequences)
- [车身截面](Quality/Contours_Section.json) · [发动机截面](Quality/Contours_Window.json) · [独立展厅构建](Site/README.md)

下载完整工程后运行 **python Source/verify_files.py** 复查 [SHA256SUMS.txt](SHA256SUMS.txt)。严格模式 --strict 同时检查未列入清单的文件。建议在安装脚本依赖或生成新文件前执行。

本作品按可见结构和所建模型设计。内部件、装配轨迹和赛道表演用于展示造型与机械关系，尺寸与动作不作为生产、维修或动态载荷计算依据。
