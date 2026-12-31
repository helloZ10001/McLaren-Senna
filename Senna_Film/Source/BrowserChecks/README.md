# 播放与画质检验

直接检查已发行影片时，先用 download.py 还原 edit、web 与 master 三组。从 Senna_Film 目录运行下列命令，使用带 libvmaf 的 FFmpeg，报告会写入同级 Web 目录下的 checks/review/Quality。第一条仅检查车门镜头，第二条比较所有互动片段和长片清晰度。

~~~sh
python Source/BrowserChecks/compare_streams.py --only door
python Source/BrowserChecks/compare_streams.py
~~~

随片的 [画质报告](../../Quality/StreamMetrics.json) 对应独立网页包中的 11 路视频。比较基准为相应的原始中间片或 4K 母版。先转换到 1920 × 1080，再按 30 fps 逐帧比较。文件哈希和总帧数可逐一核对。

## 本机构建测试

按 [网站重建说明](../../Site/README.md) 生成带 release.json 的输出目录。浏览器脚本使用这份清单和临时本地 HTTP 服务。SENNA_DEST 应指向生成的输出目录。以下为 PowerShell 示例。在其他环境中，请用相应方式设置环境变量。可以指定 CHROMIUM_PATH 选择已安装的 Chromium 浏览器。

~~~powershell
npm install --prefix Source
$env:SENNA_DEST = (Resolve-Path ../output/senna).Path
node Source/BrowserChecks/boundaryQA.cjs
node Source/BrowserChecks/abrQA.cjs
node Source/BrowserChecks/recoveryQA.cjs
node Source/BrowserChecks/trafficQA.cjs
node Source/BrowserChecks/earlyQA.cjs
node Source/BrowserChecks/rangeQA.cjs --shaped
node Source/BrowserChecks/screening.cjs --watch
node Source/BrowserChecks/realtime.cjs
~~~

- boundaryQA 检查切换视频分段和清晰度时，前后帧能否连续解码。
- abrQA、trafficQA、earlyQA 和 rangeQA 模拟网络波动、反复拖动进度和章节跳转。
- recoveryQA 检查请求中断后的恢复。screening 和 realtime 用于实际播放。
- 部分脚本会在输出目录的 checks/review 中写入或替换测试文件。请保留独立的构建副本。

[浏览器测量记录](../../Quality/Browser)来自 108 秒网页剪辑的发行前检查。包含桌面和移动视口、限速、本地服务与当时的 HTTPS 连续播放记录。它们描述当时的测试条件，无法预测不同设备或托管节点的实时速度。GitHub Pages 的 4K 档另用 HLS 分段传输。
