import uuid
import subprocess
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from database import engine, Base, get_db
from models import User, VideoTask
from schemas import (
    UserRegister, UserLogin, UserOut, Token,
    VideoGenerate, VideoOut, VideoUpdate, VideoGenerateV2,
)
from auth import hash_password, verify_password, create_access_token, get_current_user, get_admin_user
from video_gen_v2 import generate_video_v2

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Video Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

VIDEO_DIR = Path(__file__).parent / "videos"
VIDEO_DIR.mkdir(exist_ok=True)
app.mount("/videos", StaticFiles(directory=str(VIDEO_DIR)), name="videos")

STYLE_COLORS = {
    "电影感": ("0B1D3A", "C9A96E"),
    "二次元": ("FF6B9D", "FFFFFF"),
    "写实": ("2D5016", "FFFFFF"),
    "水墨风": ("F5F0E8", "2C1810"),
    "赛博朋克": ("1A0030", "00FFFF"),
}

FONT_PATH = "C\\:/Windows/Fonts/msyh.ttc"


def generate_video_file(prompt: str, style: str, width: int, height: int, duration: int, task_id: int) -> str:
    filename = f"task_{task_id}_{uuid.uuid4().hex[:8]}.mp4"
    filepath = VIDEO_DIR / filename

    bg_color, text_color = STYLE_COLORS.get(style, STYLE_COLORS["写实"])
    fps = 24
    safe_prompt = prompt[:80]
    fs_big = max(20, height // 14)
    fs_small = max(12, height // 28)

    # Build a clean, visually appealing filter chain:
    # 1. Animated gradient background (geq)
    # 2. Style watermark at top
    # 3. Main prompt centered with border/shadow
    # 4. Frame counter at bottom right
    vf_parts = [
        # Animated gradient: creates moving color waves
        f"geq=r='clip(30+80*sin((X+Y)/100+T*1.5)+40*cos(Y/80+T*2.1),0,255)':"
        f"g='clip(30+80*sin((X+Y)/110+T*1.8)+40*cos(X/90+T*2.4),0,255)':"
        f"b='clip(30+80*sin((X+Y)/120+T*2.0)+40*cos((X+Y)/95+T*1.7),0,255)'",

        # Title bar at top
        f"drawtext=fontfile='{FONT_PATH}':text='AI 视频生成 | {style}':"
        f"fontcolor={text_color}@0.6:fontsize={fs_small}:"
        f"x=20:y=12:borderw=1:bordercolor=black@0.3",

        # Main text centered with thick border for readability
        f"drawtext=fontfile='{FONT_PATH}':text='{safe_prompt}':"
        f"fontcolor={text_color}:fontsize={fs_big}:"
        f"x=(w-text_w)/2:y=(h-text_h)/2-10:borderw=3:bordercolor=black@0.6",

        # Frame counter
        f"drawtext=fontfile='{FONT_PATH}':text='%{{eif\\:n\\:d}} / %{{eif\\:{fps * duration}\\:d}}':"
        f"fontcolor={text_color}@0.5:fontsize=14:"
        f"x=w-text_w-20:y=h-text_h-16:borderw=1:bordercolor=black@0.3",
    ]
    vf = ",".join(vf_parts)

    # Two-stage generation: video first, then merge with audio
    temp_video = filepath.with_suffix(".tmp.mp4")

    cmd_video = [
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", f"color=c=0x{bg_color}:s={width}x{height}:d={duration}:r={fps}",
        "-vf", vf,
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
        "-pix_fmt", "yuv420p",
        str(temp_video),
    ]

    try:
        subprocess.run(cmd_video, capture_output=True, timeout=120, check=True)
    except subprocess.CalledProcessError:
        # Fallback: just text on solid color
        vf_simple = (
            f"drawtext=fontfile='{FONT_PATH}':text='{safe_prompt}':"
            f"fontcolor={text_color}:fontsize={fs_big}:"
            f"x=(w-text_w)/2:y=(h-text_h)/2:borderw=3:bordercolor=black@0.5"
        )
        cmd_simple = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"color=c=0x{bg_color}:s={width}x{height}:d={duration}:r={fps}",
            "-vf", vf_simple,
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
            "-pix_fmt", "yuv420p",
            str(temp_video),
        ]
        subprocess.run(cmd_simple, capture_output=True, timeout=120, check=True)

    # Now add audio
    if temp_video.exists() and temp_video.stat().st_size > 500:
        cmd_audio = [
            "ffmpeg", "-y",
            "-i", str(temp_video),
            "-f", "lavfi",
            "-i", f"sine=frequency=220:duration={duration}:volume=0.05",
            "-f", "lavfi",
            "-i", f"sine=frequency=330:duration={duration}:volume=0.04",
            "-filter_complex",
            "[1:a]lowpass=f=400,adelay=0|400[e1];"
            "[2:a]lowpass=f=600,adelay=200|600[e2];"
            "[e1][e2]amix=inputs=2:duration=longest,volume=0.08[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "64k", "-shortest",
            str(filepath),
        ]
        try:
            subprocess.run(cmd_audio, capture_output=True, timeout=60, check=True)
        except subprocess.CalledProcessError:
            # If audio merge fails, just rename temp
            temp_video.rename(filepath)

    # Cleanup temp file
    if temp_video.exists():
        try: temp_video.rename(filepath)
        except: pass

    if filepath.exists():
        return f"/videos/{filename}"

    return create_placeholder_video(filename)


def create_placeholder_video(filename: str) -> str:
    """Create a minimal placeholder when FFmpeg is unavailable."""
    filepath = VIDEO_DIR / filename
    try:
        # Try simplest FFmpeg command
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi",
            "-i", "color=c=0x1E1E3C:s=320x240:d=1:r=1",
            "-frames:v", "1", str(filepath)
        ], capture_output=True, timeout=30, check=True)
        if filepath.exists():
            return f"/videos/{filename}"
    except Exception:
        pass

    # Minimal mp4 bytes as last resort
    filepath.write_bytes(
        b'\x00\x00\x00\x1cftypmp42\x00\x00\x00\x00mp42mp41'
        b'\x00\x00\x00\x08free'
    )
    return f"/videos/{filename}"


# ==================== Auth Routes ====================

@app.post("/api/auth/register", response_model=Token)
def register(data: UserRegister, db: Session = Depends(get_db)):
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail="Username already exists")
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email already exists")

    user = User(
        username=data.username,
        email=data.email,
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": user.id})
    return Token(access_token=token, token_type="bearer", user=UserOut.model_validate(user))


@app.post("/api/auth/login", response_model=Token)
def login(data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user.id})
    return Token(access_token=token, token_type="bearer", user=UserOut.model_validate(user))


@app.get("/api/auth/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)


# ==================== Video Routes ====================

@app.post("/api/videos/generate", response_model=VideoOut)
def generate_video(
    data: VideoGenerate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = VideoTask(
        user_id=user.id,
        prompt=data.prompt,
        style=data.style,
        width=data.width,
        height=data.height,
        duration=data.duration,
        status="processing",
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    video_url = generate_video_file(data.prompt, data.style, data.width, data.height, data.duration, task.id)
    task.video_url = video_url
    task.status = "completed"
    db.commit()
    db.refresh(task)

    return VideoOut.model_validate(task)


@app.post("/api/videos/generate-v2", response_model=VideoOut)
async def generate_video_v2_endpoint(
    data: VideoGenerateV2,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = VideoTask(
        user_id=user.id,
        prompt=data.topic,
        style=data.style,
        width=data.width,
        height=data.height,
        duration=0,
        status="processing",
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    video_url = await generate_video_v2(
        data.topic, data.style, data.width, data.height, data.duration, task.id
    )
    task.video_url = video_url
    task.status = "completed" if video_url else "failed"
    db.commit()
    db.refresh(task)

    return VideoOut.model_validate(task)


@app.get("/api/videos", response_model=list[VideoOut])
def list_videos(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return [
        VideoOut.model_validate(v)
        for v in db.query(VideoTask)
        .filter(VideoTask.user_id == user.id)
        .order_by(VideoTask.created_at.desc())
        .all()
    ]


@app.get("/api/videos/{video_id}", response_model=VideoOut)
def get_video(video_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    task = db.query(VideoTask).filter(VideoTask.id == video_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Video not found")
    if task.user_id != user.id and not user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")
    return VideoOut.model_validate(task)


# ==================== Admin Routes ====================

@app.get("/admin/videos", response_model=list[VideoOut])
def admin_list_videos(db: Session = Depends(get_db), _: User = Depends(get_admin_user)):
    return [
        VideoOut.model_validate(v)
        for v in db.query(VideoTask).order_by(VideoTask.created_at.desc()).all()
    ]


@app.get("/admin/users", response_model=list[UserOut])
def admin_list_users(db: Session = Depends(get_db), _: User = Depends(get_admin_user)):
    return [UserOut.model_validate(u) for u in db.query(User).order_by(User.created_at.desc()).all()]


@app.patch("/admin/videos/{video_id}", response_model=VideoOut)
def admin_update_video(
    video_id: int,
    data: VideoUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_admin_user),
):
    task = db.query(VideoTask).filter(VideoTask.id == video_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Video not found")
    if data.status is not None:
        task.status = data.status
    if data.video_url is not None:
        task.video_url = data.video_url
    db.commit()
    db.refresh(task)
    return VideoOut.model_validate(task)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
