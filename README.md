# AI 视频生成平台

基于 FastAPI + React 的 AI 视频生成平台，支持用户注册登录、视频生成和管理后台。

## 功能

- **用户系统**：注册、登录、JWT 认证
- **视频生成**：输入提示词，选择风格（写实/电影感/二次元/水墨风/赛博朋克），生成带动态背景和音乐的 MP4
- **管理后台**：管理员查看所有视频和用户
- **5 种视觉风格**：每种风格有独特的配色和动态渐变背景

## 技术栈

| 层 | 技术 |
|---|---|
| 前端 | React 18 + Vite + Tailwind CSS |
| 后端 | Python FastAPI + SQLite |
| 认证 | JWT (PyJWT + bcrypt) |
| 视频渲染 | FFmpeg (geq 动态渐变 + drawtext + sine 音频) |

## 快速启动

### 1. 安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 启动后端

```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. 安装前端依赖

```bash
cd frontend
npm install
```

### 4. 启动前端

```bash
cd frontend
npm run dev
```

### 5. 访问

打开浏览器访问 `http://localhost:5173`

## API 文档

后端启动后访问 `http://localhost:8000/docs` 查看 Swagger API 文档。

## 管理员设置

注册后，手动将用户设为管理员：

```bash
sqlite3 backend/app.db "UPDATE users SET is_admin=1 WHERE username='你的用户名';"
```

## 项目结构

```
├── backend/
│   ├── main.py          # FastAPI 入口 + API 路由
│   ├── models.py        # 数据库模型 (User, VideoTask)
│   ├── schemas.py       # Pydantic 请求/响应模型
│   ├── auth.py          # JWT 认证
│   ├── database.py      # SQLite 连接
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── pages/
│       │   ├── LoginPage.tsx
│       │   ├── RegisterPage.tsx
│       │   ├── GeneratorPage.tsx  # 视频生成工作台
│       │   └── AdminPage.tsx      # 管理后台
│       └── components/
│           ├── Navbar.tsx
│           └── VideoPreview.tsx
```
