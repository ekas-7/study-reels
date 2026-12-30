# How it works

| Step | Code | Reads | Writes |
| --- | --- | --- | --- |
| Extract | `tools/extract.py` | The PDF | `units.json`, `units.md`, page and figure images |
| Script | Claude, following `.claude/skills/pdf-to-reels/SKILL.md` | `units.md`, images | `visual.json`, `script.json` |
| Gate | `tools/coverage.py` | Units, script | `output/<name>/coverage.md` |
| Voice | `tools/voice.py` | Script, `config.json` | One sound per line, with word times and a mouth track |
| Build | `tools/build.py` | Script, voice, `template/`, sprites | One HyperFrames project per reel |
| Render | `tools/hf` (HyperFrames) | The project | `output/<name>/reel-<id>.mp4` |
| Verify | `tools/coverage.py --final` | The finished reels | The verdict |

Everything up to `output/` lives in `work/<name>/` and can be made again, except `script.json` and `visual.json`. `work/` is not
committed, so copy those two somewhere safe if you want to keep them.

`tools/add_host.py` is separate: it turns a sprite sheet into a host. See [Characters](CHARACTERS.md).

## What counts as covered

Each sentence, bullet, heading and table row in the PDF is a numbered unit. A unit is covered when:

1. a beat lists it in `covers`, and
2. that beat's speech and card contain **all** its numbers and acronyms, and at least 70% of its other key words.

The gate also fails if a diagram or scanned page has not been read, or if the PDF has words that ended up in no unit. Running headers,
footers and page numbers are left out and listed at the end of `coverage.md`.

`verify` then transcribes each reel and compares it with the script (at least 80% of key words), and checks that it was rendered from the
current script and has the right length.

**What this cannot tell you:** whether an explanation is correct, or whether a diagram was read correctly. That is why the skill has
Claude compare the script with the pages, and why a person should look before publishing.

## Good to know

- Lines are cached by text and voice settings, so changing one line re-speaks one line.
- Text stays inside the area that Instagram, TikTok and Shorts leave free of buttons.
- Lip-sync swaps only the mouth between two frames, following the loudness of the voice 12 times a second.
- A reply comes in 0.14 s after the other speaker; the same speaker pauses 0.26 s. Both are at the top of `tools/build.py`.
- The music is a quiet synthesised loop made by `tools/build.py`, so there is nothing to license. `music_volume` 0 turns it off.
- To change the look, edit `template/`, not `work/<name>/reels/`, which is overwritten on every build.
