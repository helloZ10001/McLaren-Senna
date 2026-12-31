# 迈凯伦塞纳 · 独立互动展厅

> [在线展厅](https://helloz10001.github.io/McLaren-Senna/) · [分组下载与校验](../Download/README.md) · [全部发行附件](https://github.com/helloZ10001/McLaren-Senna/releases/tag/v1.0.0)
>
> 网页版的图片链接使用预览图。原图、视频与配套媒体按目录保存在发行附件中。以下本地路径适用于恢复后的工程。

先解压，再从本目录启动本地服务。使用 Python 3.10 或更高版本。

~~~sh
python serve.py
~~~

打开终端显示的本机地址，按 Ctrl + C 停止。也可以指定端口，例如 **python serve.py 8178**。服务仅监听本机。浏览器需要启用 JavaScript 和 WebGL 2。影片、章节、字幕、模型、材质与图片均由 site 目录提供。不要用文件管理器直接双击网页。

如要自托管，请把 site 的内容整体放入同一目录，保持子目录不变，并允许 HTTP Range 请求。

## 影片和模型

在首页点「播放影片」观看 1 分 48 秒的影片。播放器可切换清晰度、字幕和章节。模型展厅可展开车门、拆开主要总成，也可以换色。完整母版另见发行附件。重建说明见 Senna_Film/Site/README.md。
