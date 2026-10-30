# 本次代码包验证

日期：2026-10-30。

- 项目自有 Python 脚本通过 AST 语法检查。
- doctor 实际识别 FFmpeg、ffprobe、Node.js。
- vendor 中 yt-dlp 2026.10.26 和 edge-tts 7.3.1 能通过项目入口加载，下载器版本与配音 CLI 帮助执行成功。
- OpenFilm CLI 入口通过 Node.js 语法检查。
- 扫描自有代码及导出模板，未发现 GitHub token、常见 API key 或私钥标记。随后处理了 GitHub 对上游 yt-dlp 内置服务密钥常量的检测，将五个适配文件的常量改为环境变量，详见 SOURCE_SECURITY.md。
- 源码快照清单包含每个文件的 SHA-256；ZIP 完整性检查通过。

尚未验证：全新 Windows 环境 npm/pip 网络安装、全新机器从零补素材并渲染。原始本机流程曾实际生成五条视频，不能代替此导出包在新机器的端到端验收。

仓库目标：tangqianrong019-dev/ai-video-generator 的 hongsuda-workflow/ 目录。上传使用已授权的 GitHub CLI 与 Git；远端结果以仓库提交记录为准。
