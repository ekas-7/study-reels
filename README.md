# Study Reels

Drop in a PDF of notes, get vertical anime-host reels (1080x1920) for Instagram, YouTube Shorts and TikTok that together teach
**every point in the notes**. One host explains, a second one reacts and asks. Voice and video are made on your Mac.

```mermaid
flowchart LR
    pdf[PDF notes] --> extract[Extract numbered points]
    extract --> script[Claude writes script.json]
    script --> gate{Every point covered?}
    gate -- no --> script
    gate -- yes --> voice[Kokoro speaks each line]
    voice --> build[Build HyperFrames project]
    build --> render[Check layout, render MP4]
    render --> verify[Whisper listens back]
```

## Quick start

Needs an Apple silicon Mac. Full list and problems: [docs/SETUP.md](docs/SETUP.md).

```bash
./setup.sh
```

Then open this folder in Claude Code, put a PDF in `input/`, and say **"make reels from this PDF"**. Finished reels and a
point-by-point coverage table land in `output/<name>/`.

To see it work without writing anything, run the included example:

```bash
./reels example
```

## Commands

| Command | What it does |
| --- | --- |
| `./reels extract input/notes.pdf` | PDF to numbered points in `work/notes/` |
| `./reels extract input/notes.pdf 10-11` | Only those pages, in `work/notes-p10-11/`: good for a trial |
| `./reels cover notes` | Is every point in the script? |
| `./reels build notes` | Speak the lines and build the reels, without rendering |
| `./reels look notes 01` | Stills of a built reel |
| `./reels make notes` | Gate, voice, build, layout check, render. Add ids (`01 03`) to do only some |
| `./reels verify notes` | Coverage, plus a transcription of the finished reels compared with the script |
| `./reels example` | Extract, make and verify the example in `examples/https-notes/` |
| `./reels rank` | Rank posted reels and say what to do next. Copy [log-template.csv](strategies/log-template.csv) to `output/analytics/log.csv` and fill in your numbers; the rules are in the [growth plan](strategies/growth-plan.md) |

## Docs

| Page | For |
| --- | --- |
| [Setup](docs/SETUP.md) | Installing, and fixing common errors |
| [Script format](docs/SCRIPT.md) | Every field of `script.json`: speakers, moods, cards, and the `scenes` style |
| [Strategies](strategies/README.md) | What makes anime-hosted reels go viral: topics, motion, images, tests |
| [Voices](docs/VOICES.md) | Switching voice pairs, tuning pitch and speed |
| [Characters](docs/CHARACTERS.md) | Changing hosts, and making your own (with the image prompt) |
| [How it works](docs/HOW_IT_WORKS.md) | The code, the coverage rules and their limits |

## What is in the repo

    reels, setup.sh          the commands
    config.json              hosts, voices, colours, volume
    tools/                   extract, coverage, voice, build, add_host, enlarge_sheet
    template/                the look of a reel (HTML)
    host/characters/         sprites, one folder per host and outfit
    .claude/skills/          the steps Claude follows
    examples/                a small PDF with its finished script
    input/ work/ output/     your PDFs, generated files, finished reels (never committed)

## Before you publish

- **100% covered means every point is present, not that every explanation is right.** Read the script or watch the reel first.
- **Some sprites are fan art, for non-commercial use only.** `yor`, `shinobu`, `hinata`, `maki`, `mitsuri` and `annie` are characters
  that belong to their publishers. This project is not affiliated with or endorsed by them. The art comes from
  [waifu-desk](https://github.com/ekas-7/waifu-desk), which is non-commercial. `jeanne` looks like a *Fate/Grand Order* character, so
  treat her the same way, and `momo` too, because where her design comes from is not confirmed. Do not monetise reels made with any of them.
- **Check the two default hosts too.** `midori` and `hana` were made with an image generator. Before you use them, make sure its terms
  allow it and that neither looks too much like an existing character. See [Characters](docs/CHARACTERS.md).
- The voices are synthetic Kokoro voices, not copies of any actress. Instagram, YouTube and TikTok each have rules on labelling
  AI-made content; check them.
