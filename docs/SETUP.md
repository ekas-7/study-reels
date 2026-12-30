# Setup

## What you need

| Tool | Why | Install |
| --- | --- | --- |
| Apple silicon Mac | The voice runs on its GPU (MLX) | |
| [uv](https://docs.astral.sh/uv/) | Python environments | `brew install uv` |
| ffmpeg | Audio, frames, video | `brew install ffmpeg` |
| Node.js 22 or newer | HyperFrames | `brew install node` |
| HyperFrames skill for Claude Code | Renders the reels | `npx hyperframes skills update` |
| whisper-cli and its `small.en` model | `./reels verify` | `brew install whisper-cpp` |
| Claude Code | Writes the scripts | |

Then:

```bash
./setup.sh
```

It installs the Python parts and tells you about anything missing. If the Annie app from waifu-desk is installed, its Kokoro voice is
reused. Otherwise setup makes its own copy in `.venv-voice/`, about 1.3 GB, and the voice model downloads the first time it speaks.

The whisper model must be at `~/.cache/hyperframes/whisper/models/ggml-small.en.bin`. HyperFrames puts it there the first time
you transcribe something with `small.en`.

## Problems

| You see | Do this |
| --- | --- |
| `Cannot find module .../plugin-cli.mjs` | The HyperFrames skill is not in `~/.claude/skills/hyperframes`. Install it |
| Setup seems stuck | PyMuPDF is 67 MB. On a slow connection stop it and run `./setup.sh` again |
| `has not been read by eye yet` | A diagram or scanned page needs an entry in `visual.json`: see [Script format](SCRIPT.md#visualjson) |
| `the voice is out of date` | The script changed after the voice was made. Use `./reels build` or `make`, not `tools/build.py` |
| `failed its layout check` | Open `work/<name>/reels/<id>/check.json`. Usually a card has too much text |
| `was rendered from an older script` | Run `./reels make <name> <id>` again |
| `LONG: split it` | The reel is over `max_seconds` in `config.json`. Make it two |
| `speech does not match the script` | Listen to the reel. If a word is mispronounced, add `say_as` |
| `whisper-cli or its small.en model is missing` | `verify` will not pass without them, on purpose |
