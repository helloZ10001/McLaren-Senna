# 独立网页播放器

> [在线展厅](https://helloz10001.github.io/McLaren-Senna/) · [分组下载与校验](../Download/README.md) · [全部发行附件](https://github.com/helloZ10001/McLaren-Senna/releases/tag/v1.0.0)
>
> 网页版的图片链接使用预览图。原图、视频与配套媒体按目录保存在发行附件中。以下本地路径适用于恢复后的工程。

以发行包中的 Web/site 为输入，生成可放在子目录中的静态作品页。在项目根目录执行。请使用 Python 3.11 及以上版本，预先将 FFmpeg、FFprobe 加入 PATH。输出位置请使用新的空目录。

~~~sh
python Pages/build.py ../Exhibition
~~~

启动任意支持 HTTP Range 的本地静态服务器，以输出目录为根目录进行检查。部署时保留 .nojekyll、ultra、字幕和索引文件的相对位置。4K 流使用 HLS 分段传输，页面也保留较低清晰度的 MP4 路径。在片库中点选章节，可直接跳到对应镜头。分段与原始 4K 文件使用同一时间轴。

hls.light.min.js 是随作品分发的 hls.js 浏览器构建，授权条款保存在 [HLS-LICENSE.txt](HLS-LICENSE.txt)。仓库的 gh-pages 分支包含可直接托管的静态成品。

## 1080P 快速定位

手动选择 1080P 时，播放器直接读取带有文件头索引的 7.4 Mbps 视频。自动清晰度继续按网络状况分段请求，4K 以 HLS 分段传输原片的音视频流，不重新编码。这样从片尾切换清晰度时可以直接定位到附近的关键帧。

若从 v1.0.0 发行附件开始还原，直接打开 Web/site 即可使用原始展厅。要复现最新的 GitHub Pages 版本，请在下载并解压后使用主分支的 [build.py](build.py) 替换项目内的 Pages/build.py，再运行上面的构建命令。

## 网页三维展厅

[查看整车](https://helloz10001.github.io/McLaren-Senna/studio/) · [查看左正时链条与链轮](https://helloz10001.github.io/McLaren-Senna/studio/#unit/chain.L)

点开部件控制面板，可将当前姿态、整组或剖面导出为静态 GLB。分件识别工具可单独导出选中的部件。导出运算在浏览器本地完成。网页使用轻量模型，精细版分件另见[下载索引](../Download/Studies/README.md)。

WebGL/bundle 内已附可直接使用的文件。运行 Pages/build.py 会自动将它们装入网页。调整三维交互逻辑后，可在项目根目录重新打包。需要恢复 Web/site 目录，并按 Senna/Source/Viewer/package.json 安装依赖。使用干净的构建目录以免混用不同版本的哈希文件。

~~~sh
node Pages/WebGL/build.cjs
python Pages/build.py ../Exhibition
~~~
