"""Checks for the tools YOU write in Labs 2.2 and 2.3.

A check is skipped until the tool exists in video_tools.py.
When all of these pass, your tools work. Run: uv run pytest -q
"""

import json
import os
from pathlib import Path

import pytest

os.chdir(Path(__file__).resolve().parent.parent)

try:
    import solution_tools as tools  # only on the trainer's machine
except ImportError:
    import video_tools as tools

SAMPLE = "input/sample.mp4"


def needs(name: str):
    return pytest.mark.skipif(not hasattr(tools, name), reason=f"write the {name} tool first")


def info(text: str) -> dict:
    return json.loads(text[text.index("{"):])


@needs("add_title")
def test_lab22_add_title_keeps_the_length():
    before = info(tools.get_video_info(SAMPLE))["duration_seconds"]
    result = tools.add_title(path=SAMPLE, text='My "first" agent: v1', output="output/check_title.mp4")
    assert abs(info(result)["duration_seconds"] - before) < 0.2


@needs("add_title")
def test_lab22_add_title_writes_only_to_output():
    with pytest.raises(ValueError):
        tools.add_title(path=SAMPLE, text="Hi", output="input/overwrite.mp4")


@needs("remove_silences")
def test_lab23_remove_silences_makes_it_shorter():
    before = info(tools.get_video_info(SAMPLE))["duration_seconds"]
    result = tools.remove_silences(path=SAMPLE, output="output/check_nopause.mp4")
    assert info(result)["duration_seconds"] < before - 5, "the sample has four pauses of 2.5 seconds"


@needs("transcribe")
def test_lab23_transcribe_hears_the_words():
    text = tools.transcribe(path=SAMPLE)
    assert "agent" in text.lower()
    assert Path("output/sample.srt").read_text().startswith("1\n")


@needs("add_captions")
def test_lab23_add_captions_makes_a_video():
    if not Path("output/sample.srt").exists():
        tools.transcribe(path=SAMPLE)
    result = tools.add_captions(path=SAMPLE, subtitles="output/sample.srt", output="output/check_captions.mp4")
    assert info(result)["has_audio"]
