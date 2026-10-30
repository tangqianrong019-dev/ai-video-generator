# 源码快照中的服务密钥处理

yt-dlp 的上游发布包包含部分网站使用的服务端点密钥常量。GitHub 接收代码时将其识别为疑似密钥，因此本项目将以下五个站点适配文件中的对应常量改为环境变量读取，没有上传密钥值。

默认的 Bilibili 等其他站点适配代码未因此修改。以下少数站点在需要该密钥的接口上，需要设置自己的合法配置；否则相关接口可能失败。也可根据 requirements.txt 安装官方原版 yt-dlp，自行管理运行时依赖。

- vendor/yt_dlp/extractor/cybrary.py：`YTDLP_CYBRARY_SERVICE_KEY_1`
- vendor/yt_dlp/extractor/googledrive.py：`YTDLP_GOOGLEDRIVE_SERVICE_KEY_1`
- vendor/yt_dlp/extractor/shahid.py：`YTDLP_SHAHID_SERVICE_KEY_1`
- vendor/yt_dlp/extractor/stacommu.py：`YTDLP_STACOMMU_SERVICE_KEY_1`, `YTDLP_STACOMMU_SERVICE_KEY_2`
- vendor/yt_dlp/extractor/wrestleuniverse.py：`YTDLP_WRESTLEUNIVERSE_SERVICE_KEY_1`

这些修改只适用于导出的 GitHub 代码副本，原有视频制作目录下的部署未改动。
