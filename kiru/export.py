"""FFmpeg export helpers. Cut in re-encode mode for accurate scene boundaries."""
import re
import shutil
import subprocess
from pathlib import Path
from .scenes import Scene


def locate_ffmpeg() -> str:
    executable = shutil.which("ffmpeg")
    if not executable:
        raise RuntimeError("FFmpeg is missing. Install it and add ffmpeg.exe to PATH.")
    return executable


def export_scenes(video: str | Path, scenes: list[Scene], output_dir: str | Path, *, preset: str = "medium", use_nvenc: bool = False, on_progress=None, is_cancelled=None) -> list[Path]:
    """Export each scene. Existing files are preserved, and no shell is invoked."""
    if preset not in {"ultrafast", "veryfast", "medium", "slow"}:
        raise ValueError("Invalid x264 preset")
    source = Path(video)
    if not source.is_file():
        raise FileNotFoundError(source)
    ffmpeg = locate_ffmpeg()
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    name = re.sub(r"[^\w.-]+", "_", source.stem, flags=re.UNICODE)[:72] or "video"
    created = []
    for index, scene in enumerate(scenes, 1):
        if is_cancelled is not None and is_cancelled():
            break
        target = destination / f"{name}_scene_{index:04d}.mp4"
        if target.exists():
            raise FileExistsError(f"Refusing to overwrite: {target}")
        encoder = (["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "20"] if use_nvenc
                   else ["-c:v", "libx264", "-preset", preset, "-crf", "18"])
        args = [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-n", "-ss", f"{scene.start:.6f}", "-i", str(source), "-t", f"{scene.duration:.6f}", *encoder, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(target)]
        try:
            completed = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", check=False)
        except OSError as exc:
            raise RuntimeError(f"Failed to start FFmpeg: {exc}") from exc
        if completed.returncode != 0:
            target.unlink(missing_ok=True)
            raise RuntimeError(f"FFmpeg failed on scene {index}: {completed.stderr[-1200:]}")
        created.append(target)
        if on_progress:
            on_progress(index, len(scenes))
    return created
