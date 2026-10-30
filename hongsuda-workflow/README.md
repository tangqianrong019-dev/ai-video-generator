# 鸿速达素材下载与自动剪辑工具

本项目整理自实际部署并制作过鸿速达宣传视频的 Windows 工具链。包含部署版本的 OpenFilm、yt-dlp 和 edge-tts 源码快照，以及配音、配乐混音、字幕、LOGO、竖向裁切和五条视频批量导出的脚本。

## 组成

| 组件 | 本机部署版本 | 功能 |
| --- | --- | --- |
| OpenFilm | 0.2.6 | HTML 视频工程、Studio 编辑器与渲染 |
| yt-dlp | 2026.10.26 | 通过公开 URL 下载可访问的视频 |
| edge-tts | 7.3.1 | 在线中文配音，运行时需要网络 |
| FFmpeg / ffprobe | 本机测试版本 9.0 | 裁切、字幕、混音、编码、验证 |

`vendor/` 保留实际安装的软件包源码、发布附带的 Studio 构建文件和许可证；并非三个上游仓库全部 Git 历史的镜像。yt-dlp 五个适配文件中的上游服务密钥已改为环境变量，差异及影响见 [SOURCE_SECURITY.md](SOURCE_SECURITY.md)。上游地址与快照校验见 `source-manifest.json`。不将整个项目统一改称 MIT，第三方组件分别遵守原许可证。

## Windows 部署

测试环境：Python 3.11、Node.js 22.2 以上、FFmpeg 含 libass 和 rubberband。安装好 Node、Python、FFmpeg 后，在项目根目录运行：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup.ps1
.venv/Scripts/python.exe scripts/video_tools.py doctor
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/openfilm.ps1 doctor
```

Python 使用 `requirements-core.txt` 安装依赖，并优先加载随项目保存的 yt-dlp 与 edge-tts。`requirements.txt` 另外记录可通过 pip 重装的同版本工具清单。Node 依赖由 `package-lock.json` 锁定。

所有运行目录默认位于项目内的 `runtime/`，导出位于 `output/`。将项目放到 E 盘即可将这些生成文件保存在 E 盘；启动器将相关临时目录及缓存也设置到项目内。保留现有本机配置目录，不把其内容提交到仓库。

## 下载与配音

```powershell
.venv/Scripts/python.exe scripts/video_tools.py download "视频URL" --no-playlist
.venv/Scripts/python.exe scripts/video_tools.py tts --voice zh-CN-YunxiNeural --text "鸿速达国际物流" --write-media runtime/voice.mp3
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/openfilm.ps1 open examples/openfilm/小新解说_意大利EUB_V3_卡通男声
```

OpenFilm HTML/CSS 工程位于 `examples/openfilm/`。其原始媒体引用清单在各工程的 `assets-manifest.json`；媒体文件本身不随代码上传，需补充到对应的 `assets/` 文件夹。OpenFilm 首次运行可能下载所需浏览器。

## 五条批量剪辑

`workflows/account026.py` 是本次五条广告最终实际使用脚本的可移植副本。文案在 `examples/account026/copy/`；素材 URL、文件名、配音配置在 `examples/account026/media-manifest.json`。脚本是针对该批次的流程，不是通用的全自动电影剧情理解系统。

1. 准备 `runtime/account026/film-01.mp4` 至 `film-05.mp4`，以及清单中五首音乐的指定文件名。
2. 执行 `python scripts/video_tools.py batch prepare` 生成五套配音和时间轴。
3. 执行 `python scripts/video_tools.py batch render` 导出至 `output/`。

通过项目虚拟环境执行上面的 Python 命令。`HSD_WORKDIR` 可覆盖工作目录。默认使用 Windows 黑体字体；`HSD_FONT` 可指定本机已安装粗体字体文件。字体不随代码分发。

当前编码器默认 Intel QSV；没有 Intel 硬件编码器时设置 `$env:HSD_VIDEO_ENCODER='libx264'` 使用软件编码。LOGO 与公司名一起出现，字幕加粗，主画面采用竖向裁切。最终模板已经删除此前底部审片提示文字。

## 数据范围与验证

- 包含开源组件源码、剪辑脚本、HTML/CSS 工程、示例文案、LOGO、依赖、启动脚本和本次整理清单。
- 不包含账号密钥、Cookies、浏览器资料、运行缓存、第三方影视片段、配乐、配音音频或导出视频。
- 公开可访问或可下载不等于可用于商业广告；媒体使用权与工具源码许可证分别判断。品牌 LOGO 不因仓库公开而授予商标使用权。
- 原始本机部署已经实际渲染过视频；此导出代码包的检查范围以 `VALIDATION.md` 为准，不把静态检查写成全新机器部署成功。

仓库位置：https://github.com/tangqianrong019-dev/ai-video-generator/tree/main/hongsuda-workflow 。本目录是独立的 Windows 工作流；仓库原有 backend/frontend Web 应用与它分别运行，尚未将两者集成为同一界面。
