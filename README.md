<div align="center">

<img src="frontend/public/vite.svg" width="80" alt="logo">

# AI Video Generator · 智能视频生成平台

**一句话描述**：输入一个主题，AI 全自动完成脚本创作 → 素材搜索 → 语音合成 → 字幕叠加 → 视频合成，输出完整 MP4。

[![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.136-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite-5-646CFF?logo=vite)](https://vitejs.dev)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-3-06B6D4?logo=tailwindcss)](https://tailwindcss.com)
[![FFmpeg](https://img.shields.io/badge/FFmpeg-8-007808?logo=ffmpeg)](https://ffmpeg.org)

</div>

---

## Windows 素材下载与鸿速达剪辑工作流

本仓库另外保存了实际部署的 **OpenFilm + yt-dlp + edge-tts + FFmpeg** 工作流，包含工具源码快照、依赖、启动入口、HTML 剪辑工程和五条广告批量剪辑脚本。

- [完整代码与部署说明](hongsuda-workflow/README.md)
- [源码版本及文件校验清单](hongsuda-workflow/source-manifest.json)
- [本次验证范围](hongsuda-workflow/VALIDATION.md)

该 Windows 工作流与下方原有的 Web 应用分别运行；账号配置、浏览器缓存、影视素材及导出视频不包含在代码仓库中。

---

## 项目概览

这是一个**全栈 AI 视频自动生成平台**，参考 MoneyPrinterTurbo 的核心思路，从零实现完整的视频生产流水线。用户输入一个主题（例如"人工智能发展史"），系统自动完成：

> **主题** → **DeepSeek 生成分镜脚本** → **Pexels 搜索实拍素材** → **Edge TTS 语音合成** → **FFmpeg 视频合成（图片+配音+字幕+背景音乐）** → **输出 MP4**

同时提供**用户认证系统**、**管理后台**和**快速生成模式**（文字渐变背景 + 音乐），覆盖不同使用场景。

---

## 功能亮点

### 智能成片模式（V2）
- 集成 **DeepSeek API**，自动将主题拆解为 5-8 个分镜场景
- 集成 **Pexels API**，每场景自动搜索匹配的高清实拍图片
- 集成 **Edge TTS**（微软免费 TTS），生成自然中文旁白配音
- **FFmpeg filter_complex** 合成：图片序列 → 字幕叠加 → 配音合并 → 背景音乐混音

### 快速生成模式（V1）
- 输入提示词，选择 5 种视觉风格（写实/电影感/二次元/水墨风/赛博朋克）
- FFmpeg `geq` 滤镜生成动态渐变背景 + `drawtext` 中文渲染 + `sine` 环境音

### 用户系统
- JWT 认证（注册 / 登录 / Token 刷新）
- bcrypt 密码哈希，PyJWT 签发 Token
- 角色权限：普通用户 → 管理员

### 管理后台
- 视频管理：查看全平台所有生成记录（ID / 用户 / 提示词 / 状态 / 时间）
- 用户管理：查看所有注册用户列表及角色

### 前端交互
- React 18 + Tailwind CSS 深色主题 UI
- Tab 切换"智能成片" / "快速生成"两种模式
- 实时生成状态反馈 + HTML5 Video 预览 + 历史记录画廊

---

## 技术栈

| 层级 | 技术 | 选型原因 |
|---|---|---|
| **后端框架** | Python FastAPI | 原生 async/await，完美适配高延迟 AI API 调用；自动生成 Swagger 文档 |
| **数据库** | SQLite + SQLAlchemy ORM | 零配置，嵌入式，适合原型快速迭代 |
| **认证** | PyJWT + bcrypt | 无状态 Token，不需要 Redis/Session 存储 |
| **AI 脚本** | DeepSeek Chat API | 国产大模型，中文理解能力强，价格低 |
| **素材搜索** | Pexels API | 免费图库 API，高质量实拍照片 |
| **语音合成** | Edge TTS | 微软免费 TTS，支持 `zh-CN-XiaoxiaoNeural` 自然女声 |
| **视频合成** | FFmpeg (subprocess) | 工业级视频处理，filter_complex 链式滤镜，无额外 Python 依赖 |
| **前端** | React 18 + Vite + Tailwind CSS | 组件化开发，HMR 热更新，Utility-first CSS 快速构建 UI |
| **状态管理** | React Hooks (useState/useEffect) | 轻量场景无需引入 Redux |

### 为什么不用 MoviePy？

MoviePy 在 Windows 上的安装依赖复杂（需 numpy + imageio + 多个编解码器），且内部调用 FFmpeg。本项目直接使用 FFmpeg subprocess，更轻量、更可控。

---

## 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│                       Frontend (React)                       │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────────┐  │
│  │ 登录/注册 │ │ 智能成片  │ │ 快速生成  │ │  管理后台     │  │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └───────┬───────┘  │
└───────┼────────────┼────────────┼────────────────┼──────────┘
        │            │            │                │
        ▼            ▼            ▼                ▼
┌─────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌────────────┐  │
│  │ Auth 路由 │  │ V1 路由   │  │ V2 路由   │  │ Admin 路由 │  │
│  │ /api/auth │  │ /api/    │  │ /api/    │  │ /admin/    │  │
│  │ register  │  │ videos/  │  │ videos/  │  │ videos     │  │
│  │  login    │  │ generate │  │ gen-v2   │  │ users      │  │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └─────┬──────┘  │
│       │             │             │               │         │
│       ▼             ▼             ▼               ▼         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              SQLAlchemy ORM → SQLite                  │   │
│  │         users 表  |  video_tasks 表                  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
        │                        │
        ▼                        ▼
┌──────────────┐    ┌──────────────────────────┐
│   DeepSeek   │    │     FFmpeg Pipeline       │
│   生成脚本    │    │  图片 → 字幕 → 配音 → BGM │
└──────────────┘    └──────────────────────────┘
        │
        ▼
┌──────────────┐    ┌──────────────┐
│   Pexels     │    │   Edge TTS   │
│   搜索图片    │    │   语音合成    │
└──────────────┘    └──────────────┘
```

### V2 智能成片数据流

```
用户输入主题
    │
    ▼
DeepSeek API ──► [{narration, image_keyword}, ...]  (JSON 分镜脚本)
    │
    ├──► Pexels API ──► 下载图片到本地
    │
    ├──► Edge TTS ──► 每场景生成 MP3 配音
    │
    ▼
FFmpeg compose_video()
    ├── 每场景: 图片 + 字幕 (drawtext) → MP4 切片
    ├── 视频切片 concat (filter_complex)
    ├── 音频切片 concat (filter_complex)
    └── 视频 + 配音 + BGM 混合 → 最终 MP4
```

---

## 快速启动

### 前置要求

- Python 3.10+
- Node.js 18+
- FFmpeg（需在 PATH 中，Windows 下载 [gyan.dev](https://www.gyan.dev/ffmpeg/builds/)）

### 1. 克隆项目

```bash
git clone https://github.com/tangqianrong019-dev/ai-video-generator.git
cd ai-video-generator
```

### 2. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 3. 配置 API Key（可选）

编辑 `backend/video_gen_v2.py`，填入你的 API Key：

```python
DEEPSEEK_KEY = "sk-your-deepseek-key"   # https://platform.deepseek.com
PEXELS_KEY = "your-pexels-key"          # https://www.pexels.com/api
```

> 不配置也不影响使用——"快速生成"模式（V1）和用户系统完全本地运行，无需任何 API Key。

### 4. 启动后端

```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

API 文档：http://localhost:8000/docs

### 5. 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问：http://localhost:5173

### 6. 设置管理员

```bash
cd backend
python -c "import sqlite3; c=sqlite3.connect('app.db'); c.execute(\"UPDATE users SET is_admin=1 WHERE username='你的用户名'\"); c.commit()"
```

---

## 项目结构

```
├── backend/
│   ├── main.py              # FastAPI 入口 + 全部路由
│   ├── models.py            # User / VideoTask SQLAlchemy 模型
│   ├── schemas.py           # Pydantic 请求/响应模型
│   ├── auth.py              # JWT + bcrypt 认证逻辑
│   ├── database.py          # SQLite 连接 & session 管理
│   ├── video_gen_v2.py      # 智能成片完整流水线
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── App.tsx          # 路由配置 + 认证守卫
│       ├── api.ts           # 前端 API 封装（fetch + JWT Header）
│       ├── pages/
│       │   ├── LoginPage.tsx       # 登录（渐变背景卡片）
│       │   ├── RegisterPage.tsx    # 注册（表单校验）
│       │   ├── GeneratorPage.tsx   # 核心生成页（双模式 Tab）
│       │   └── AdminPage.tsx       # 管理后台（视频/用户表格）
│       └── components/
│           ├── Navbar.tsx          # 导航栏（角色感知）
│           └── VideoPreview.tsx    # 视频预览组件
└── README.md
```

---

## API 接口一览

| 方法 | 路径 | 认证 | 说明 |
|---|---|---|---|
| POST | `/api/auth/register` | 否 | 用户注册 |
| POST | `/api/auth/login` | 否 | 登录，返回 JWT |
| GET | `/api/auth/me` | JWT | 获取当前用户信息 |
| POST | `/api/videos/generate` | JWT | 快速生成（V1：渐变背景+文字） |
| POST | `/api/videos/generate-v2` | JWT | 智能成片（V2：AI 全自动） |
| GET | `/api/videos` | JWT | 我的视频列表 |
| GET | `/api/videos/{id}` | JWT | 视频详情 |
| GET | `/admin/videos` | JWT+Admin | 全平台视频 |
| GET | `/admin/users` | JWT+Admin | 全平台用户 |
| PATCH | `/admin/videos/{id}` | JWT+Admin | 修改视频状态 |

---

## 演示截图

> 打开 http://localhost:5173 即可看到以下界面：

```
┌─ 导航栏 ─────────────────────────────────────────────────┐
│ [AI] 视频生成    工作台    管理后台    |  admin (管理员) 退出 │
└──────────────────────────────────────────────────────────┘
┌──────────────────────────────────────────────────────────┐
│  [智能成片 (AI 全自动)]  [快速生成]                         │
│                                                          │
│  ┌─ 左侧输入区 ───────────┐  ┌─ 右侧预览区 ─────────────┐  │
│  │                        │  │                         │  │
│  │  视频主题              │  │   ┌─────────────────┐    │  │
│  │  ┌──────────────────┐  │  │   │                 │    │  │
│  │  │ 输入主题...       │  │  │   │   Video Player  │    │  │
│  │  └──────────────────┘  │  │   │                 │    │  │
│  │                        │  │   └─────────────────┘    │  │
│  │  视觉风格              │  │                         │  │
│  │  [🎬] [🎥] [🌸] [🖌] [🤖]│  │   状态: 已完成           │  │
│  │                        │  │   风格: 写实             │  │
│  │  分辨率                │  │   分辨率: 1920 x 1080    │  │
│  │  [横屏] [竖屏] [方形]   │  │   [下载视频]             │  │
│  │                        │  │                         │  │
│  │  [===== 生成智能视频 =====] │                         │  │
│  └────────────────────────┘  └─────────────────────────┘  │
│                                                          │
│  ┌─ 历史记录 ──────────────────────────────────────────┐  │
│  │ [缩略图] [缩略图] [缩略图] [缩略图] [缩略图] ...      │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────┘
```

---

## 技术决策与思考

### 为什么分 V1 和 V2 两条生成路径？

- **V1（快速生成）**：纯本地 FFmpeg 渲染，无需任何外部 API。适合快速迭代 UI 和验证视频合成逻辑。
- **V2（智能成片）**：完整 AI 流水线，集成 DeepSeek + Pexels + Edge TTS。面向最终用户的核心功能。

两条路径共享同一个数据库、认证系统和前端 UI，通过 Tab 无缝切换。

### FFmpeg 合成为什么用 filter_complex 而非 concat demuxer？

Windows 路径含中文时，concat demuxer 的 `file` 指令有编码问题。`filter_complex` 的 `concat` 滤镜通过输入流索引操作，不依赖文件系统编码。

### 为什么选择 Edge TTS 而非 Azure TTS SDK？

Edge TTS 是免费的，不需要 Azure 订阅。通过 `edge-tts` Python 库调用，支持与 Azure TTS 相同的高质量神经语音（如 `zh-CN-XiaoxiaoNeural`）。

---

## License

MIT
