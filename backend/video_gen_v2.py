"""
MoneyPrinterTurbo-style video generation.
Pipeline: Topic -> DeepSeek script -> Pexels images -> Edge TTS -> FFmpeg composite
"""
import asyncio
import json
import os
import re
import subprocess
import tempfile
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

DEEPSEEK_KEY = "sk-199b66615ccd4e889a825a7e85023ea7"
PEXELS_KEY = "YdGq05IoiWlovIIZBiE8wOK1jBcoivKKXhwYIGS7LXTRjztM42IPDICQ"
FONT_PATH = "C\\:/Windows/Fonts/msyh.ttc"
VIDEO_DIR = Path(__file__).parent / "videos"
VIDEO_DIR.mkdir(exist_ok=True)

DEEPSEEK_API = "https://api.deepseek.com/chat/completions"
PEXELS_API = "https://api.pexels.com/v1/search"

SCRIPT_PROMPT = """你是一个专业视频脚本编剧。根据用户主题，生成视频分镜脚本。

必须返回纯 JSON 数组。格式：
[
  {"narration": "旁白文案（中文，30字左右）", "image_keyword": "英文搜图关键词"}
]

要求：3-4个场景，每个旁白简短精炼。主题："""


def generate_script(topic: str) -> list[dict]:
    resp = requests.post(DEEPSEEK_API, headers={
        "Authorization": f"Bearer {DEEPSEEK_KEY}", "Content-Type": "application/json",
    }, json={
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": SCRIPT_PROMPT + topic}],
        "temperature": 0.8, "max_tokens": 2000,
    }, timeout=60)
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]
    content = re.sub(r"^```(?:json)?\s*", "", content.strip())
    content = re.sub(r"\s*```$", "", content.strip())
    return json.loads(content)


def search_images(query: str, count: int = 1) -> list[str]:
    resp = requests.get(PEXELS_API, headers={"Authorization": PEXELS_KEY}, params={
        "query": query, "per_page": count, "size": "medium",
    }, timeout=30)
    resp.raise_for_status()
    urls = []
    for p in resp.json().get("photos", []):
        src = p.get("src", {})
        url = src.get("landscape") or src.get("large") or src.get("medium")
        if url:
            urls.append(url)
    return urls


def download_image(url: str, path: Path) -> bool:
    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        path.write_bytes(r.content)
        return path.stat().st_size > 100
    except Exception:
        return False


async def generate_tts(text: str, output_path: Path) -> bool:
    try:
        import edge_tts
        communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural", rate="+5%")
        await communicate.save(str(output_path))
        return output_path.exists() and output_path.stat().st_size > 100
    except Exception:
        return False


def get_audio_duration(path: Path) -> float:
    try:
        result = subprocess.run([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ], capture_output=True, text=True, timeout=10)
        return float(result.stdout.strip())
    except Exception:
        return 3.0


def compose_video(
    scene_data: list[dict],
    output_path: Path,
    width: int,
    height: int,
) -> bool:
    """Compose video using concat demuxer. Robust single-pass approach."""
    if not scene_data:
        return False

    work_dir = output_path.parent / f"compose_{uuid.uuid4().hex[:6]}"
    work_dir.mkdir(exist_ok=True)

    all_scenes = []
    all_audio_paths = []
    total_dur = 0.0

    # Step 1: Create individual video clips per scene
    for i, s in enumerate(scene_data):
        img = s.get("image")
        txt = s.get("text", "").replace("'", "'\\\\''")[:100]
        dur = s.get("duration", 3.0)
        clip = work_dir / f"s{i:02d}.mp4"

        # Video filter for this scene
        safe_txt = txt.replace(":", "\\:")
        vf = (
            f"drawtext=fontfile='{FONT_PATH}':text='{safe_txt}':"
            f"fontcolor=white:fontsize={max(18, height // 28)}:"
            f"x=(w-text_w)/2:y=h-text_h-80:borderw=2:bordercolor=black@0.6"
        )

        if img and img.exists():
            cmd = [
                "ffmpeg", "-y", "-loop", "1", "-i", str(img),
                "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                       f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,"
                       f"setsar=1,fps=24,{vf}",
                "-t", str(dur), "-c:v", "libx264", "-preset", "ultrafast",
                "-crf", "28", "-pix_fmt", "yuv420p", "-an", str(clip),
            ]
        else:
            colors = ["1A0030", "2D5016", "0B1D3A", "FF6B9D", "F5F0E8"]
            cmd = [
                "ffmpeg", "-y", "-f", "lavfi",
                "-i", f"color=c=0x{colors[i % 5]}:s={width}x{height}:r=24:d={dur}",
                "-vf", vf, "-c:v", "libx264", "-preset", "ultrafast",
                "-crf", "28", "-pix_fmt", "yuv420p", "-an", str(clip),
            ]

        try:
            result = subprocess.run(cmd, capture_output=True, timeout=60)
            if result.returncode == 0 and clip.exists() and clip.stat().st_size > 500:
                all_scenes.append(clip)
                total_dur += dur
            else:
                # debug
                err = result.stderr.decode("utf-8", errors="replace")[-200:]
                print(f"  Scene {i} clip FAIL: {err}")
        except Exception as e:
            print(f"  Scene {i} exception: {e}")
            continue

        # Collect audio
        audio = s.get("audio")
        if audio and audio.exists():
            all_audio_paths.append(audio)

    if not all_scenes:
        print("No scenes generated!")
        return False

    # Step 2: Concat video scenes using concat protocol (avoids file encoding issues)
    video_merged = work_dir / "video.mp4"
    concat_input = "|".join(str(p) for p in all_scenes)
    # Use concat filter instead of demuxer for better compatibility
    inputs = []
    filters = []
    for i, clip in enumerate(all_scenes):
        inputs.extend(["-i", str(clip)])
        filters.append(f"[{i}:v]")
    filters.append(f"concat=n={len(all_scenes)}:v=1:a=0[outv]")

    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", "".join(filters),
        "-map", "[outv]", "-c:v", "libx264", "-preset", "ultrafast",
        "-crf", "28", "-pix_fmt", "yuv420p", "-an", str(video_merged),
    ]
    r = subprocess.run(cmd, capture_output=True, timeout=120)

    if r.returncode != 0 or not video_merged.exists():
        err = r.stderr.decode("utf-8", errors="replace")[-300:] if r.stderr else ""
        print(f"Video concat failed: {err}")
        return False

    # Round duration to avoid float precision issues with FFmpeg
    td = round(total_dur, 2)

    # Step 3: Merge audio files using filter_complex (more reliable than demuxer for MP3)
    if all_audio_paths:
        audio_merged = work_dir / "audio.aac"
        # Use filter_complex aconcat (handles different formats/codecs)
        audio_inputs = []
        audio_filters = []
        for i, ap in enumerate(all_audio_paths):
            audio_inputs.extend(["-i", str(ap)])
            audio_filters.append(f"[{i}:a]")
        audio_filters.append(f"concat=n={len(all_audio_paths)}:v=0:a=1[aout]")

        cmd_audio = [
            "ffmpeg", "-y",
            *audio_inputs,
            "-filter_complex", "".join(audio_filters),
            "-map", "[aout]", "-c:a", "aac", "-b:a", "128k", str(audio_merged),
        ]
        r = subprocess.run(cmd_audio, capture_output=True, timeout=120)

        if r.returncode != 0 or not audio_merged.exists():
            err = r.stderr.decode("utf-8", errors="replace")[-200:] if r.stderr else ""
            print(f"Audio concat FAIL: {err}")
            audio_merged = None

        if audio_merged and audio_merged.exists():
            # Step 4: Merge video + narration + BGM
            cmd = [
                "ffmpeg", "-y",
                "-i", str(video_merged),
                "-i", str(audio_merged),
                "-f", "lavfi", "-i", f"sine=frequency=261:duration={td}",
                "-f", "lavfi", "-i", f"sine=frequency=392:duration={td}",
                "-filter_complex",
                "[2:a]volume=0.03,lowpass=f=500[a2];[3:a]volume=0.02,lowpass=f=700[a3];"
                "[a2][a3]amix=inputs=2:duration=longest,volume=0.06[abgm];"
                "[1:a][abgm]amix=inputs=2:duration=first:weights=1 0.15[aout]",
                "-map", "0:v", "-map", "[aout]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
                "-shortest", str(output_path),
            ]
            r = subprocess.run(cmd, capture_output=True, timeout=120)
            if r.returncode == 0:
                return output_path.exists() and output_path.stat().st_size > 10000
            else:
                err = r.stderr.decode("utf-8", errors="replace")[-200:] if r.stderr else ""
                print(f"Audio merge FAIL: {err}")
        else:
            print("Audio concat produced no file, adding BGM only")
    else:
        print("No audio paths collected")

    # Fallback: video + BGM only (no narration)
    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_merged),
        "-f", "lavfi", "-i", f"sine=frequency=220:duration={td}",
        "-filter_complex", "[1:a]volume=0.06[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
        "-shortest", str(output_path),
    ]
    r = subprocess.run(cmd, capture_output=True, timeout=60)
    if r.returncode == 0:
        return output_path.exists() and output_path.stat().st_size > 10000

    # Last resort: copy video only
    import shutil
    shutil.copy2(str(video_merged), str(output_path))
    return output_path.exists()


async def generate_video_v2(topic: str, style: str, width: int, height: int, duration: int, task_id: int) -> str:
    output_filename = f"task_{task_id}_{uuid.uuid4().hex[:8]}.mp4"
    output_path = VIDEO_DIR / output_filename
    work_dir = Path(tempfile.mkdtemp(prefix="v2_", dir=VIDEO_DIR))

    try:
        print(f"[V2] Step 1/4: DeepSeek script for '{topic}'...")
        scenes = generate_script(topic)
        print(f"[V2] Got {len(scenes)} scenes")

        print("[V2] Step 2/4: Pexels images (parallel)...")
        scene_data = []
        for i, scene in enumerate(scenes):
            scene_data.append({
                "image": None, "text": scene["narration"],
                "keyword": scene.get("image_keyword", topic),
                "urls": search_images(scene.get("image_keyword", topic), 1),
                "index": i,
            })

        # Parallel download images
        def download_one(sd):
            if sd["urls"]:
                img_path = work_dir / f"img_{sd['index']:02d}.jpg"
                for url in sd["urls"]:
                    if download_image(url, img_path):
                        sd["image"] = img_path
                        return
        with ThreadPoolExecutor(max_workers=4) as pool:
            pool.map(download_one, scene_data)

        print("[V2] Step 3/4: Edge TTS (parallel)...")
        # Generate all TTS in parallel
        tts_tasks = []
        for sd in scene_data:
            audio_path = work_dir / f"audio_{sd['index']:02d}.mp3"
            sd["audio_path"] = audio_path
            tts_tasks.append(generate_tts(sd["text"], audio_path))
        tts_results = await asyncio.gather(*tts_tasks)

        for sd, tts_ok in zip(scene_data, tts_results):
            sd["audio"] = sd["audio_path"] if tts_ok else None
            sd["duration"] = get_audio_duration(sd["audio_path"]) if tts_ok else 3.0
            print(f"  Scene {sd['index'] + 1}: TTS={'OK' if tts_ok else 'FAIL'}, Img={'OK' if sd['image'] else 'NONE'}")

        # If user specified a target duration, limit scenes and cap durations
        if duration > 0 and scene_data:
            # Reduce scenes for short durations
            if duration <= 5:
                scene_data = scene_data[:2]  # 2 scenes for 3-5s
            elif duration <= 10:
                scene_data = scene_data[:3]  # 3 scenes for 6-10s
            total = sum(sd["duration"] for sd in scene_data)
            if total > 0:
                ratio = duration / total
                for sd in scene_data:
                    sd["duration"] = max(1.0, round(sd["duration"] * ratio, 2))
            print(f"[V2] Duration capped to ~{duration}s ({len(scene_data)} scenes, ratio={ratio:.2f})")

        print("[V2] Step 4/4: FFmpeg compose...")
        ok = compose_video(scene_data, output_path, width, height)

        if ok:
            return f"/videos/{output_filename}"
        return ""

    except Exception as e:
        print(f"[V2] Pipeline failed: {e}")
        import traceback
        traceback.print_exc()
        return ""
    finally:
        import shutil
        shutil.rmtree(work_dir, ignore_errors=True)
