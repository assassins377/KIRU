import pytest
from kiru.scenes import Scene, detect_scenes
from kiru.export import export_scenes


def test_scene_duration():
    scene = Scene(1.0, 3.5)
    assert scene.duration == 2.5


@pytest.mark.parametrize("start,end", [(-1, 3), (3, 3), (5, 2)])
def test_invalid_scene(start, end):
    with pytest.raises(ValueError):
        Scene(start, end)


def test_nonexistent_video(tmp_path):
    with pytest.raises(FileNotFoundError):
        detect_scenes(tmp_path / "missing.mp4")


def test_invalid_threshold(tmp_path):
    with pytest.raises(ValueError):
        detect_scenes(tmp_path / "missing.mp4", threshold=0)


def test_export_checks_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        export_scenes(tmp_path / "absent.mkv", [], tmp_path / "out")
