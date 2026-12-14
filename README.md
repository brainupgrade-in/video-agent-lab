# Video Agent lab

Build your first AI agent: a video editor you control with plain English.

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/brainupgrade-in/video-agent-lab)

Click the button. Everything is already installed in the codespace, so you can start the lab straight away.

## What is inside

| Part | What it does | Open source? |
|---|---|---|
| **OpenCode** | The agent harness. It runs the agent loop: ask the model, call a tool, send back the result, repeat. | Yes |
| OpenCode free models | The "brain" that decides which tool to call. Pick one tagged **Free** with `/models`. | Open-weight models |
| `video_tools.py` | The tools: small Python functions that edit video with **ffmpeg**. Shared with OpenCode over **MCP**. | Yes (ffmpeg, MCP SDK) |
| `.opencode/agents/video-editor.md` | The agent: its instructions, and a rule that lets it use only the video tools. | Yes |
| `make_sample.py` | Makes `input/sample.mp4`, a test video with a voice, using **Piper** text-to-speech. | Yes |
| faster-whisper | Speech-to-text, used in Lab 2.3 for captions. | Yes |

## Words used in this lab

- **Agent**: a program where an AI model decides the next step, uses tools, looks at the result, and repeats until the task is done.
- **Tool**: a function the agent may call. The model only *asks* for a tool. Your code runs it.
- **Harness**: the program that runs the agent loop and the tools. Here that is OpenCode.
- **MCP (Model Context Protocol)**: an open standard for giving tools to an agent. One MCP server works with many agent harnesses.
- **ffmpeg**: a free command-line program that can cut, crop and convert almost any video.

## Quick start

```bash
opencode                      # then press Tab until the bottom bar says "video-editor"
```

Ask it:

> Cut input/sample.mp4 to the part from 2 to 12 seconds, then make it vertical for Instagram Reels.

Watch it call `get_video_info`, `trim_video` and `make_vertical` one by one. Open the result in `output/`: right-click it, then **Download**.

## Your own video

Drag a short clip (under 1 minute) from your computer into the `input/` folder in the Explorer panel. Do not use a clip with private information: the model sees the file names and, from Lab 2.3, the words spoken in it.

## Rules the tools follow

- They read videos only from `input/` or `output/`.
- They write new videos only into `output/`. Your original is never changed.
- The video-editor agent cannot run shell commands. The tools are the only way it can touch a video.

## Check the tools

```bash
uv run pytest -q
```

## If something goes wrong

- **"Free usage limit reached"**: type `/models` and pick another model tagged **Free**.
- **The agent says a tool is missing**: type `/mcp` in OpenCode to see if the `video` tools are connected.
- Anything else: post the exact error in the class comments or the WhatsApp group.

When you finish, stop the codespace (github.com/codespaces → ⋯ → Stop) to save your free monthly hours.
