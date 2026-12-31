# 原始渲染序列 · 3840 × 2160

[完整素材页](https://github.com/helloZ10001/McLaren-Senna/releases/tag/v1.0.0-frames) · [保存 restore_frames.py](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/restore_frames.py) · [逐帧索引](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/Frames.json) · [校验值](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/SHA256SUMS.txt)

共 29 镜、3,240 张 4K PNG、2,076 份相机与投影记录、270 份截面交线。81 份 ZIP 合计 26.31 GB。每个压缩包都可以独立解压。画面按镜头渲染，尚未应用调色、标注或音轨。只看正片请用[播放器](https://helloz10001.github.io/McLaren-Senna/#film)。

下载恢复脚本后，在脚本所在目录运行。推荐按镜头选择，镜头代号区分大小写。脚本支持断点续传与 SHA-256 校验。完整素材和下载缓存合计约 52.63 GB，请为文件系统和后续合成额外留出空间。

~~~sh
python restore_frames.py --list
python restore_frames.py --shot Link --shot Disc --dest Senna_Work
python restore_frames.py --group all --dest Senna_Work
~~~

原始编号的 1,164 张图像位于 original，其余 2,076 张图像、相机数据与交线位于 master。两者都是 Senna_Work 的下级目录。每个分卷名称末尾两组数字是镜内起止帧，从 0 开始。下表的剪辑帧从 1 开始，与 Blender 一致。

## 空间有限时逐卷恢复

[下载单文件脚本](https://github.com/helloZ10001/McLaren-Senna/raw/main/Download/Frames/restore_compact.py) · [查看源码](Frames/restore_compact.py)

脚本先验证分卷，再展开并逐文件核对 SHA-256。每次只在目标目录中暂存一个新分卷，最大约 462 MB。完整恢复建议留出 28 GB，恢复结构片建议留出 11 GB。重新执行会跳过校验通过的文件，保留已有的修改。手动指定的缓存目录只用于读取。检查已展开文件时，把 [Frames.json](Frames/Frames.json) 放到脚本旁边即可离线核对。

~~~sh
python restore_compact.py --group all --dest Senna_Work
python restore_compact.py --group structure --dest Senna_Work
python restore_compact.py --shot Disc --dest Senna_Work
python restore_compact.py --group all --dest Senna_Work --verify
~~~

## 48.5 秒结构片原图

[结构片](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0/McLaren_Senna.mp4)以 24 帧每秒播放。该片全部 1,164 张图像也用于 30 帧每秒的展示片，镜头顺序有所不同。下列命令选取对应的 15 个镜头，共 31 份 ZIP，下载量约 9.77 GB。恢复后按 original 目录中的 00000.png 至 01163.png 连续读取。

~~~sh
python restore_frames.py --shot Approach --shot Dihedral --shot Pilot --shot Display --shot Wheel --shot Disc --shot Suspension --shot TwinTurbo --shot ValveTrain --shot Bores --shot CylinderHead --shot Disassembly --shot Assembly --shot Airbrake --shot Profile --dest Senna_Work
~~~

## 全部镜头

| 镜头 | 内容 | 剪辑帧 | 数量 | 原始图像分卷 |
| --- | --- | ---: | ---: | --- |
| Link | 正时链的节距 | 1–102 | 102 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-01-Link-0000-0033.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-01-Link-0034-0067.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-01-Link-0068-0101.zip) |
| Foil | 尾翼端板 | 103–192 | 90 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-02-Foil-0000-0044.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-02-Foil-0045-0089.zip) |
| Optic | 日间行车灯 | 193–288 | 96 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-03-Optic-0000-0047.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-03-Optic-0048-0095.zip) |
| Approach | 迈凯伦塞纳 | 289–384 | 96 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-04-Approach-0000-0047.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-04-Approach-0048-0095.zip) |
| Orbit | 完整环视 | 385–678 | 294 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-05-Orbit-0000-0041.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-05-Orbit-0042-0083.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-05-Orbit-0084-0125.zip) · [04](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-05-Orbit-0126-0167.zip) · [05](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-05-Orbit-0168-0209.zip) · [06](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-05-Orbit-0210-0251.zip) · [07](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-05-Orbit-0252-0293.zip) |
| Profile | 左侧轮廓 | 679–828 | 150 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-06-Profile-0000-0037.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-06-Profile-0038-0074.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-06-Profile-0075-0111.zip) · [04](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-06-Profile-0112-0149.zip) |
| Dihedral | 双面角车门 | 829–924 | 96 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-07-Dihedral-0000-0047.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-07-Dihedral-0048-0095.zip) |
| Pilot | 驾驶舱 | 925–996 | 72 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-08-Pilot-0000-0035.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-08-Pilot-0036-0071.zip) |
| Display | 翻转仪表 | 997–1050 | 54 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-09-Display-0000-0026.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-09-Display-0027-0053.zip) |
| Seal | 中央锁止 | 1051–1146 | 96 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-10-Seal-0000-0031.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-10-Seal-0032-0063.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-10-Seal-0064-0095.zip) |
| Wheel | 前轮转向 | 1147–1200 | 54 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-11-Wheel-0000-0026.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-11-Wheel-0027-0053.zip) |
| Rim | 轮组分层 | 1201–1380 | 180 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-12-Rim-0000-0044.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-12-Rim-0045-0089.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-12-Rim-0090-0134.zip) · [04](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-12-Rim-0135-0179.zip) |
| Disc | 碳陶制动盘 | 1381–1428 | 48 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-13-Disc-0000-0047.zip) |
| Suspension | 双叉臂悬架 | 1429–1488 | 60 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-14-Suspension-0000-0059.zip) |
| Section | 纵剖车体 | 1489–1638 | 150 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-15-Section-0000-0037.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-15-Section-0038-0074.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-15-Section-0075-0111.zip) · [04](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-15-Section-0112-0149.zip) |
| TwinTurbo | 双涡轮动力总成 | 1639–1710 | 72 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-16-TwinTurbo-0000-0035.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-16-TwinTurbo-0036-0071.zip) |
| ValveTrain | 曲柄连杆与配气 | 1711–1818 | 108 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-17-ValveTrain-0000-0035.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-17-ValveTrain-0036-0071.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-17-ValveTrain-0072-0107.zip) |
| Bores | 缸体与活塞 | 1819–1890 | 72 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-18-Bores-0000-0035.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-18-Bores-0036-0071.zip) |
| CylinderHead | 左列缸盖 | 1891–1950 | 60 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-19-CylinderHead-0000-0029.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-19-CylinderHead-0030-0059.zip) |
| Window | 气缸剖面 | 1951–2070 | 120 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-20-Window-0000-0039.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-20-Window-0040-0079.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-20-Window-0080-0119.zip) |
| Spread | 动力总成分解 | 2071–2242 | 172 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-21-Spread-0000-0042.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-21-Spread-0043-0085.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-21-Spread-0086-0128.zip) · [04](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-21-Spread-0129-0171.zip) |
| Return | 动力总成装配 | 2243–2430 | 188 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-22-Return-0000-0046.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-22-Return-0047-0093.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-22-Return-0094-0140.zip) · [04](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-22-Return-0141-0187.zip) |
| Disassembly | 整车分解 | 2431–2514 | 84 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-23-Disassembly-0000-0041.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-23-Disassembly-0042-0083.zip) |
| Assembly | 总成合拢 | 2515–2592 | 78 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-24-Assembly-0000-0038.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-24-Assembly-0039-0077.zip) |
| Airbrake | 空气制动 | 2593–2652 | 60 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-25-Airbrake-0000-0029.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-25-Airbrake-0030-0059.zip) |
| Grid | 驶出维修区 | 2653–2774 | 122 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-26-Grid-0000-0040.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-26-Grid-0041-0080.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-26-Grid-0081-0121.zip) |
| Chase | 赛道追拍 | 2775–2936 | 162 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-27-Chase-0000-0039.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-27-Chase-0040-0080.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-27-Chase-0081-0121.zip) · [04](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-27-Chase-0122-0161.zip) |
| Pass | 直道掠影 | 2937–3060 | 124 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-28-Pass-0000-0040.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-28-Pass-0041-0082.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-28-Pass-0083-0123.zip) |
| Hero | 尾声 | 3061–3240 | 180 | [01](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-29-Hero-0000-0044.zip) · [02](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-29-Hero-0045-0089.zip) · [03](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-29-Hero-0090-0134.zip) · [04](https://github.com/helloZ10001/McLaren-Senna/releases/download/v1.0.0-frames/P15-29-Hero-0135-0179.zip) |

[影片重建与检查](../Senna_Film/README_中文.md) · [主发行版下载说明](README.md)
