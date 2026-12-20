# 东校园 · 2026

本项目在 Blender 5.3.1 制作中山大学广州校区东校园的室外三维模型与动画。成片按原生 1920 × 1080、24 帧/秒制作，时长 108 秒。

![中山大学东校园](output/封面.jpg)

[23 个镜头](output/镜头一览.jpg) · [建模核对图](output/东校园建模核对图.png) · [资料与取舍](output/说明.md)

GitHub 仓库收录源码、预览和核对数据。下文列出完整本地工作区的文件。视频、工程、导览、参考原图和第三方素材未纳入 Git，重新渲染前需补齐相应资源。

## 交付目录

| 文件 | 用途 |
| --- | --- |
| `output/中山大学东校园 · 2026.mp4` | 带配乐、双语地名和 23 个章节的 H.264/AAC 成片 |
| `output/分享版/东校园_1080p.mp4` | 直接从 16 位渲染帧两遍压制的较小文件，保留分辨率、章节与配乐 |
| `output/东校园_Blender工程包.zip` | 用于整体转移的独立工程包，包含工程、配乐与场地索引 |
| `output/中山大学东校园_2026.blend` | 内含几何、材质、贴图、动画和配乐。内嵌音频已通过异地副本混音验证 |
| `output/东校园导览.html` | 在浏览器中按地图选镜头，可切换建筑轮廓和三维俯视图。与成片、封面放在一起 |
| `output/东校园建模核对图.png` | 30 处场地索引和模型轮廓叠合 |
| `output/楼群投影核对.csv` | 50 个建筑或连体组团的平面抽查数据 |
| `output/镜头表.csv` | 入点、出点、焦距及帧号，第 1 帧对应影片零时刻 |
| `output/镜头一览.jpg` | 含全部镜头、地点和起始时间的一页预览 |
| `output/配乐/从江岸到东园.wav` | 48 kHz、24 位原始配乐。和工程一起复制可保留剪辑条的相对源路径 |
| `output/剧照/` | 每个镜头一张无字幕调色图 |
| `output/说明.md` | 参考链接、2026 年变动及重建边界 |

## 工程结构

- `references/maps` 留存公示图、校园导览图和 OpenStreetMap 数据快照，`references/axis`、`references/library`、`references/sports` 存放局部建模资料。`references/media` 内的抽帧仅作外观参考。
- `assets/pbr` 为光照及材质源文件，`assets/audio` 为单音库和许可。牌匾矢量轮廓、校园标识和动态路径在 `src` 内。
- `src/survey.py` 读取公示图图层，`src/geo.py` 将开放街图投影到以图书馆为原点的本地米制平面。`ground.py` 处理路网、河道、高程和场地边界。
- `academic.py`、`north.py`、`west.py`、`residential.py` 负责各片区。`archway.py`、`monument.py`、`library.py`、`sports.py` 和 `avenue.py` 负责牌坊、纪念广场、图书馆、运动设施、入口与道路节点。
- `grove.py`、`landscape.py` 和 `life.py` 为乔灌木、街道设施、车辆和师生建立共享实例。`traffic.py`、`walkers.py`、`motion.py` 生成行走、单车与车辆的对象变换及形态键。无需自动运行 Python 脚本即可播放。
- `assemble.py` 将模型组装到 Blender，`package_scene.py` 打包素材，`shading.py` 管理材质、天光与空气透视。`sequence.py` 是 23 个镜头和时间轴的依据。
- `music.py` 以 80 BPM 创作 36 小节器乐曲。`editor.py` 读取完成降噪的 16 位 PNG，完成调色、地名、淡入淡出、章节、配乐与编码。`verify_video.py` 完整解码并检查规格、时间轴和帧间变化。
- `build/parts`、`build/maps`、`build/frames` 分别为网格缓存、平面处理结果和终版渲染帧。`checks` 为检查图与试片，可能对应早期版本。交付文件以 `output` 为准。

## 本机工作流程

本次制作环境为 Apple Silicon、macOS、Blender 5.3.1、Python 3.13 和 FFmpeg 9.1。脚本依赖系统字体 Hiragino Sans GB、Songti、Avenir Next。已打包的 Blender 工程和影片均不需要虚拟环境。以下命令用于在相同环境中复现和修改项目。

### 准备

在新工作目录建立虚拟环境时使用以下命令。已存在可用 `.venv` 时可直接跳过。

```sh
uv venv --python 3.13 .venv
uv pip install --python .venv/bin/python -r requirements.txt
```

### 查看和继续渲染

```sh
.venv/bin/python src/guard.py --check
.venv/bin/python src/progress.py --list
./render.sh
./edit.sh
```

`render.sh` 使用本目录内的打包工程。渲染只补齐预期分辨率下尚无有效文件的帧。可用 `./render.sh --only 5,7 --out build/review` 在独立目录重出纪念广场与图书馆。修改工程后应使用新的帧目录，以免混用旧帧。重新剪辑可用 `.venv/bin/python src/guard.py --prep -u src/editor.py --source build/frames --target build/新版.mp4`。替换默认的输出路径即可保留之前的成片。

为避免内存叠加，`src/guard.py` 只启动一个受控 Blender 进程，使用项目锁并检查同机 Blender、可用内存估计、进程物理内存占用、系统压力和交换空间增长。正式渲染的一批至多 18 帧。Cycles 使用 Metal 光线追踪和固定采样种子，先写含颜色、法线、反照率和深度的多层 EXR。释放场景后单独启动 Blender 合成器进行降噪和空气透视处理，再写入 16 位 PNG。每个文件写完后才改为正式文件名。原始 EXR 在相应 PNG 保存成功后移除。

遇到资源不足或检测到另一个 Blender 时，脚本会阻止新任务启动，或仅停止本项目的子进程。退出码 75 表示保护性暂停。查看 `build/logs/resources.jsonl` 和对应分段日志即可定位原因。系统状态稳定后重跑同一命令即可续渲。该保护针对这台 32 GiB Mac 实测设置，无法保护通过图形界面或其他命令独立启动的任务。

生成适合传输的副本时可以执行 `./share.sh`。使用与主片相同的调色和字幕，从源帧做两遍 H.264 编码，再单独逐帧解码验证。完整交付检查可执行 `.venv/bin/python src/delivery_qc.py`。使用 `.venv/bin/python src/distribute.py` 更新可移植工程包。

### 刷新导览

交付导览已内嵌轮廓底图和三维正射俯视图。更新几何后，可在电影渲染结束后用 `./atlas.sh` 重新输出正射底图并打包导览。该机位北向朝上，以图书馆为坐标原点，地面覆盖范围与核对图一致。相机指针按当前播放帧与焦距计算，扇形仅示意水平方向。

### 从资料重新构建

```sh
./build.sh
```

默认重建副本位于 `build/东校园重建.blend`。重建会刷新生成的网格、镜头表、配乐、核对图和导览，保留已经打包的交付工程。复现只需本地文件。单独重新核对工程可运行以下命令。

```sh
.venv/bin/python src/guard.py 'output/中山大学东校园_2026.blend' -P src/audit_scene.py
.venv/bin/python src/guard.py --prep src/verify_video.py
```

`build/logs/audit_scene.json` 记录 69 个相机抽查点、贴图和声音检查。`checks/validation` 保存编解码信息、帧间亮度数据、响度结果和成片抽帧。工程资料的来源和使用边界见[成片说明](output/说明.md)。
