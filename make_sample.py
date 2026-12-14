"""Make input/sample.mp4: a 16:9 test video with a voice and long pauses.

It uses only open-source tools: Piper (text-to-speech) and ffmpeg.
The pauses are there on purpose, so Lab 2.3 has silences to remove.
Run: uv run make_sample.py
"""

import subprocess
import tempfile
import wave
from pathlib import Path

from piper_tts import PiperVoice

VOICE = "en_US-lessac-medium"
VOICE_DIR = Path.home() / ".cache" / "piper"
LINES = [
    "Hi! I am learning agentic AI.",
    "Today I will build an agent that edits videos for me.",
    "It can trim, crop, and add captions, all by itself.",
]
PAUSE_SECONDS = 2.5


def main() -> None:
    VOICE_DIR.mkdir(parents=True, exist_ok=True)
    if not (VOICE_DIR / f"{VOICE}.onnx").exists():
        subprocess.run(["python", "-m", "piper.download_voices", VOICE, "--data-dir", str(VOICE_DIR)], check=True)
    voice = PiperVoice.load(str(VOICE_DIR / f"{VOICE}.onnx"))

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        speech = tmp / "speech.wav"
        with wave.open(str(speech), "wb") as out:
            for i, line in enumerate(LINES):
                part = tmp / f"line{i}.wav"
                with wave.open(str(part), "wb") as wf:
                    voice.synthesize_wav(line, wf)
                with wave.open(str(part), "rb") as wf:
                    if i == 0:
                        out.setparams(wf.getparams())
                    silence = b"\x00" * int(PAUSE_SECONDS * wf.getframerate()) * wf.getsampwidth()
                    out.writeframes(silence)  # a long pause before every line
                    out.writeframes(wf.readframes(wf.getnframes()))
            out.writeframes(silence)

        Path("input").mkdir(exist_ok=True)
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
             "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30",
             "-i", str(speech), "-shortest",
             "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac",
             "input/sample.mp4"],
            check=True,
        )
    print("Made input/sample.mp4")


if __name__ == "__main__":
    main()
