# KIRU — Anime Scene Cutter

A local Windows desktop app for detecting anime shot boundaries and exporting individual video clips.

> **v0.2.0-alpha1**: Early working architecture. Detection currently uses PySceneDetect's classical content detector, **not** TransNetV2 or a vision-language AI. Semantic scene tagging, search, preview and GPU-based neural inference are planned, not implemented.

## Features

- Russian-language PySide6 desktop interface.
- Detects hard shot cuts with adjustable threshold (lower means more cuts).
- Exports numbered MP4 scenes with FFmpeg using H.264 (libx264 or optional NVIDIA NVENC) and AAC audio.
- Progress display, cancel between clips, error reports, no overwriting existing clips.
- CPU-based scene detection. NVENC affects **export encoding only**, not detection.

## Windows setup

1. Install **Python 3.11 or 3.12** (no need to uninstall other Python versions).
2. Install FFmpeg, and ensure `ffmpeg -version` works in Command Prompt.
3. Clone this repo and run `install.bat`, then `start.bat`.
4. Select a video and output folder, then click **Начать анализ и нарезку**.

If you have Python 3.15 installed, `install.bat` explicitly looks for 3.12 or 3.11 via the Windows Python launcher; it avoids using the newest incompatible interpreter by accident.

### Manual setup

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -e .
.venv\Scripts\python.exe -m kiru
```

If 3.12 is not installed, substitute `-3.11`.

## Notes and limitations

- Hard-cut detection may mistake flashes for cuts and may miss fades. This is a baseline to compare against TransNetV2 later.
- Export re-encodes files for frame-accurate cuts. It does not preserve the source video bitstream.
- Each clip is saved independently; if an export fails, previous clips remain.
- No training weights are bundled. No downloads of AI models occur in this version.
- Use only footage you have permission to process and distribute.

## Tests

```powershell
.venv\Scripts\python.exe -m pip install -e ".[test]"
.venv\Scripts\python.exe -m pytest
```

## Roadmap

- TransNetV2 optional detector and evaluation on real anime episodes.
- Smart inference scheduling for 8/16 GB VRAM, Qwen3-VL semantic analysis, local model management.
- Scene thumbnails, preview, timeline, batch processing, search and export presets.

MIT license. Contributions welcome.
