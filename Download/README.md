# 迈凯伦塞纳 · 下载与校验

[播放正片](https://helloz10001.github.io/McLaren-Senna/#film) · [全部发行附件](https://github.com/helloZ10001/McLaren-Senna/releases/tag/v1.0.0) · [保存 download.py](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/download.py) · [附件校验值](SHA256SUMS.txt) · [恢复后的文件目录](Files.json)

使用 Python 3.11 或更新版本，无需额外依赖。请从发行附件保存脚本，进入脚本所在目录。先选一组即可，使用多个 --group 时会按附件名去重。

~~~sh
python download.py --list
python download.py --group film --dest Studio
python download.py --group all --dest Studio
~~~

**完整主发行版**需要下载约 9.47 GB，解压后约 9.80 GB。保留下载缓存时，请预留至少 21 GB 可用空间。脚本会验证每个附件，已有项目文件与恢复内容不一致时停止，避免覆盖修改。连接中断后重新执行相同命令，会尝试从已有进度继续下载。

| 分组 | 附件 | 下载量 | 内容 |
| --- | ---: | ---: | --- |
| film | 3 | 404.6 MB | 单文件 4K 正片和两种外置中文字幕 |
| model | 1 | 1.02 GB | 整车、发动机、图纸、模型原图、动画和离线查看器 |
| edit | 8 | 2.93 GB | Blender 剪辑、无字中间片、标注、声音和脚本 |
| master | 6 | 2.32 GB | 六段二进制文件，自动合并为高码率 4K 母版 |
| scenes | 2 | 901.8 MB | 29 个独立三维场景、原型工程和相机轨迹 |
| gallery | 1 | 102.0 MB | 海报和八张 4K 剧照，模型原图包含在 model 中 |
| shorts | 2 | 816.3 MB | 结构动画、微距预览与无字环绕 |
| exchange | 2 | 288.8 MB | 两份独立的网页 GLB |
| web | 1 | 869.4 MB | 可独立运行的互动展厅和本地服务器 |
| source | 1 | 28.0 MB | 影片脚本、查验报告、调色 LUT、镜头表和网页构建工具 |
| all | 23 | 9.47 GB | 主发行版的完整目录，共 781 个文件。已去除重复分发项 |

## 恢复与检查

默认下载缓存为目标目录下的 Downloads。只想取附件时加 --no-extract。将附件放在别处时，用 --cache 指向所在目录。下面的三条命令分别演示只下载、离线恢复与复查缓存。

~~~sh
python download.py --group edit --cache Packages --no-extract
python download.py --group edit --cache Packages --dest Studio --offline
python download.py --group edit --cache Packages --verify
~~~

在网页上手工下载时，把同组的 ZIP 解压到同一个空目录，保留内部目录结构。分发用的单文件、轻量包和剪辑包含有部分相同内容，按需选用。完整恢复的文件名、位置、字节数、SHA-256 和对应附件见 [Files.json](Files.json)。仓库展示的说明和缩略图为网页阅读做过调整，文件校验以发行附件中的原件为准。


## 迈凯伦母版与渲染序列

**Senna_4K.mp4.001 至 .006** 是同一部影片的连续字节段。只有全部合并后才能播放。已手动保存六个分卷时，把它们放入同一目录并执行下列命令。

~~~sh
python download.py --join --cache Packages --dest Studio
~~~

输出文件为 Studio/Senna_Film/Senna_4K.mp4，共 2,323,659,915 字节。SHA-256 为 **d6aa8590639159acd155c1f6ec4ff526ec69f5f83e2c2dc41cdf79804b0ef45d**。

以 Studio 为目标目录时，用 Blender 5.2 打开 Studio/Senna_Film/Project/Senna_Edit.blend。通道 6 为画面，7 为透明图层，8 为可选字幕。单文件正片保存在 Studio/Screening 中。两份网页模型位于 Studio/Exchange。

[渲染序列](Frames.md)单独分发，共 3,240 张 4K PNG，可按镜头下载。上表的 all 不包含这些原始帧。

另有 [V8 分组、整车和动力总成姿态](Studies/README.md)，可在[补充发行版](https://github.com/helloZ10001/McLaren-Senna/releases/tag/v1.0.0-components)单独下载。

## 发行附件索引

链接对应当前固定版本。只有原件的组成部分会列入完整组合，同内容的便携包或单文件仍可独立下载。

| 文件 | 大小 | 分组 |
| --- | ---: | --- |
| [McLaren_Senna.blend](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/McLaren_Senna.blend) | 30.7 MB | 独立下载 |
| [McLaren_Senna.glb](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/McLaren_Senna.glb) | 193.2 MB | 独立下载 |
| [McLaren_Senna.html](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/McLaren_Senna.html) | 131.1 MB | 独立下载 |
| [McLaren_Senna.mp4](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/McLaren_Senna.mp4) | 186.0 MB | shorts |
| [McLaren_Senna.pdf](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/McLaren_Senna.pdf) | 19.4 MB | 独立下载 |
| [McLaren_Senna.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/McLaren_Senna.zip) | 1.02 GB | model |
| [McLaren_Senna_Model.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/McLaren_Senna_Model.zip) | 394.6 MB | 独立下载 |
| [Senna-Edit-Audio.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Edit-Audio.zip) | 115.9 MB | edit |
| [Senna-Film-Source.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Film-Source.zip) | 28.0 MB | edit, source |
| [Senna-Graphics.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Graphics.zip) | 730.8 MB | edit |
| [Senna-Media-01.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Media-01.zip) | 535.3 MB | edit |
| [Senna-Media-02.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Media-02.zip) | 374.5 MB | edit |
| [Senna-Media-03.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Media-03.zip) | 336.6 MB | edit |
| [Senna-Media-04.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Media-04.zip) | 420.2 MB | edit |
| [Senna-Media-05.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Media-05.zip) | 388.2 MB | edit |
| [Senna-Previews.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Previews.zip) | 630.4 MB | shorts |
| [Senna-Scenes-01.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Scenes-01.zip) | 467.2 MB | scenes |
| [Senna-Scenes-02.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Scenes-02.zip) | 434.6 MB | scenes |
| [Senna-Stills.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Stills.zip) | 102.0 MB | gallery |
| [Senna-Web.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna-Web.zip) | 869.4 MB | web |
| [Senna.zh-CN.srt](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna.zh-CN.srt) | 2.6 KB | film |
| [Senna.zh-CN.vtt](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna.zh-CN.vtt) | 2.6 KB | film |
| [Senna_4K.mp4.001](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna_4K.mp4.001) | 400.0 MB | master |
| [Senna_4K.mp4.002](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna_4K.mp4.002) | 400.0 MB | master |
| [Senna_4K.mp4.003](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna_4K.mp4.003) | 400.0 MB | master |
| [Senna_4K.mp4.004](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna_4K.mp4.004) | 400.0 MB | master |
| [Senna_4K.mp4.005](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna_4K.mp4.005) | 400.0 MB | master |
| [Senna_4K.mp4.006](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna_4K.mp4.006) | 323.7 MB | master |
| [Senna_P15.pdf](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna_P15.pdf) | 11.6 MB | 独立下载 |
| [Senna_Portable.html](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna_Portable.html) | 64.7 MB | 独立下载 |
| [Senna_Showcase_4K.mp4](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna_Showcase_4K.mp4) | 404.6 MB | film |
| [Senna_V8.zip](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna_V8.zip) | 34.9 MB | 独立下载 |
| [Senna_Web_HD.glb](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna_Web_HD.glb) | 192.9 MB | exchange |
| [Senna_Web_Portable.glb](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/Senna_Web_Portable.glb) | 95.9 MB | exchange |

[返回作品首页](../README.md) · [独立网页展厅](https://helloz10001.github.io/McLaren-Senna/) · [展厅的本地运行方法](../Web/README.md)
