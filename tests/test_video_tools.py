"""Checks for the video tools. Run: uv run pytest -q
They need input/sample.mp4 (made by: uv run make_sample.py)."""

import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)

import video_tools as vt  # noqa: E402

SAMPLE = "input/sample.mp4"


def info(text: str) -> dict:
    return json.loads(text[text.index("{"):])


def test_info_reads_the_sample():
    data = info(vt.get_video_info(SAMPLE))
    assert data["width"] == 1280 and data["height"] == 720
    assert data["has_audio"]


def test_trim_keeps_the_right_length():
    data = info(vt.trim_video(SAMPLE, 2, 7, "output/test_trim.mp4"))
    assert abs(data["duration_seconds"] - 5) < 0.3


def test_vertical_is_720_by_1280():
    data = info(vt.make_vertical(SAMPLE, "output/test_vertical.mp4"))
    assert (data["width"], data["height"]) == (720, 1280)


@pytest.mark.parametrize("bad_output", ["input/overwrite.mp4", "../escape.mp4", "/tmp/x.mp4", "output/x.txt"])
def test_cannot_write_outside_output(bad_output):
    with pytest.raises(ValueError):
        vt.trim_video(SAMPLE, 0, 1, bad_output)


def test_cannot_read_outside_input_and_output():
    with pytest.raises(ValueError):
        vt.get_video_info("pyproject.toml")
