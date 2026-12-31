# 重新生成塞纳展厅

从发行包还原同级的 Senna 与 Senna_Film，使用 Python 3.12、Node.js 24 和带 libx264 的 FFmpeg。将 ffmpeg 与 ffprobe 加入 PATH，在此目录执行下列命令。

~~~sh
npm install
python prepare.py
python media.py
python adaptive.py
npm run build
npm run verify
~~~

prepare.py 把正片、字幕、时间轴与章节表放入独立缓存，按原有 108 秒剪辑生成各档清晰度。影片和镜头的输入目录分别由 SENNA_FILM 与 SENNA_MODEL 指定。SENNA_WEB 指定缓存目录，SENNA_DEST 指定输出根目录。静态资源放在输出根目录的 site 中。离线包内的 4K 档采用便于传输的压缩版，重建时可以再保留高码率母版。检查在线网页时，设置 SENNA_URL 为展厅的完整地址。

发行附件另有可直接运行的 Web 目录。无需重新编码即可查看。
