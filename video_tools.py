"""Video tools for our AI agent, served over MCP.

MCP (Model Context Protocol) is an open standard for giving tools to an AI agent.
This file is an MCP server. OpenCode starts it (see opencode.json) and shows
these tools to the model. The model can only ask for a tool by name; this code
decides what actually runs. That is the safety boundary of the agent.

How the model learns about a tool: from its name, its type hints and its
docstring. Write the docstring for the model, in plain words.

Rules every tool follows:
- Read videos only from input/ or output/.
- Write new videos only into output/. The original in input/ is never changed.
- Return a short text result. The text goes back to the model.
"""

import json
import subprocess
from pathlib import Path

from mcp.server.mcpserver import MCPServer

INPUT_DIR = Path("input")
OUTPUT_DIR = Path("output")

mcp = MCPServer("video")


# ---------- safety checks ----------

def _readable(path: str) -> Path:
    p = Path(path)
    allowed = [INPUT_DIR.resolve(), OUTPUT_DIR.resolve()]
    if not any(p.resolve().is_relative_to(d) for d in allowed):
        raise ValueError(f"{path} is outside input/ and output/. Use a file from those folders.")
    if not p.is_file():
        raise ValueError(f"{path} does not exist.")
    return p


def _writable(path: str) -> Path:
    p = Path(path)
    if not p.resolve().is_relative_to(OUTPUT_DIR.resolve()):
        raise ValueError(f"{path} is not in output/. Write results to output/, for example output/step1.mp4")
    if p.suffix.lower() != ".mp4":
        raise ValueError("Output videos must end with .mp4")
    OUTPUT_DIR.mkdir(exist_ok=True)
    return p


def _ffmpeg(*args: str) -> None:
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args],
        capture_output=True, text=True, timeout=900,
    )
    if result.returncode != 0:
        raise RuntimeError("ffmpeg failed: " + result.stderr.strip()[-500:])


def load_audio_16k(path: Path):
    """Helper for Lab 2.3, not a tool: the sound of a video as 16 kHz mono
    samples, the format the Whisper speech-to-text model expects.
    Use it like this: model.transcribe(load_audio_16k(p))"""
    import numpy as np

    raw = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path),
         "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


# ---------- the tools ----------

@mcp.tool()
def get_video_info(path: str) -> str:
    """Get the length in seconds, width, height, fps and file size of a video.
    Call this first. Example path: input/sample.mp4"""
    p = _readable(path)
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(p)],
        capture_output=True, text=True, check=True,
    ).stdout
    data = json.loads(out)
    video = next(s for s in data["streams"] if s["codec_type"] == "video")
    num, den = video["r_frame_rate"].split("/")
    return json.dumps({
        "file": str(p),
        "duration_seconds": round(float(data["format"]["duration"]), 2),
        "width": video["width"],
        "height": video["height"],
        "fps": round(int(num) / int(den), 2),
        "has_audio": any(s["codec_type"] == "audio" for s in data["streams"]),
        "size_mb": round(int(data["format"]["size"]) / 1_000_000, 2),
    })


@mcp.tool()
def trim_video(path: str, start_seconds: float, end_seconds: float, output: str) -> str:
    """Keep only the part of a video between start_seconds and end_seconds.
    output must be a new .mp4 file in output/, for example output/trimmed.mp4"""
    p, out = _readable(path), _writable(output)
    if end_seconds <= start_seconds:
        raise ValueError("end_seconds must be bigger than start_seconds")
    _ffmpeg("-ss", str(start_seconds), "-to", str(end_seconds), "-i", str(p),
            "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", str(out))
    return f"Saved {out}. " + get_video_info(str(out))


@mcp.tool()
def make_vertical(path: str, output: str) -> str:
    """Turn a video into a 9:16 vertical video (720x1280) for Reels, Shorts and
    WhatsApp Status, by cropping the centre. output must be a new .mp4 in output/"""
    p, out = _readable(path), _writable(output)
    _ffmpeg("-i", str(p),
            "-vf", "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280",
            "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", str(out))
    return f"Saved {out}. " + get_video_info(str(out))


# Lab 2.2: add your own tool here (see the assignment).


if __name__ == "__main__":
    mcp.run()  # talks to OpenCode over stdin/stdout
