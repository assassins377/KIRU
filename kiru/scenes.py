"""Scene detection, kept independent of the GUI for automated testing."""
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Scene:
    start: float
    end: float

    def __post_init__(self):
        if self.start < 0 or self.end <= self.start:
            raise ValueError("Scene boundaries must be positive and ordered")

    @property
    def duration(self) -> float:
        return self.end - self.start


def detect_scenes(video: str | Path, threshold: float = 27.0, min_seconds: float = 0.3) -> list[Scene]:
    """Detect hard cuts using PySceneDetect's content detector (not an AI model)."""
    if not 1 <= threshold <= 100:
        raise ValueError("Threshold must be between 1 and 100")
    if min_seconds < 0:
        raise ValueError("Minimum scene duration cannot be negative")
    video_path = Path(video)
    if not video_path.is_file():
        raise FileNotFoundError(video_path)
    from scenedetect import detect, ContentDetector, open_video

    source = open_video(str(video_path))
    fps = float(source.frame_rate)
    min_frames = max(1, round(fps * min_seconds))
    raw_scenes = detect(str(video_path), ContentDetector(threshold=threshold, min_scene_len=min_frames), show_progress=False)
    return [Scene(start.get_seconds(), end.get_seconds()) for start, end in raw_scenes if end.get_seconds() > start.get_seconds()]
