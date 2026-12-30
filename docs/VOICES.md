# Voices

Speech is made on the Mac by [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M). A **voice set** gives one voice to each speaker:
the `lead`, who explains, and the `partner`, who reacts. Pitch is raised a little so they sound young and lively.

| Set | Lead | Partner | Sounds like |
| --- | --- | --- | --- |
| `anime` (default) | jf_nezumi | jf_alpha | Highest, Japanese voices speaking English, with an accent |
| `bright` | af_heart | af_jessica | Clear American English, lively |
| `narrator` | af_heart | af_jessica | No pitch change, calmer and more adult |
| `cast` | her own | her own | Each host keeps the `voice` set for her under `hosts` in `config.json`, whoever she is paired with. Hosts without one use `anime` |

## Switching

Everywhere: change `"voices"` in `config.json`. For one PDF or one reel, put `"voices": "bright"` at the top of `script.json` or inside
that reel. Then run `./reels make <name>`.

Pick `bright` when the topic has many technical words: it is the easier one to follow.

## Tuning or adding a set

    "bright": {"lead":    {"voice": "af_heart",   "pitch": 3.5, "speed": 1.05},
               "partner": {"voice": "af_jessica", "pitch": 4.5, "speed": 1.18}}

- `pitch`: semitones up. 0 is the plain voice. Above about 5 it starts to sound like a cartoon chipmunk.
- `speed`: 1.0 is normal. 1.05 to 1.2 suits reels.
- `voice`: `af_` American, `bf_` British, `jf_` Japanese women; `am_`, `bm_`, `jm_` men.

How high the voices measured on one test line, before any pitch change. The reel this style was modelled on sits near 290 Hz.

| Voice | Typical pitch | Voice | Typical pitch |
| --- | --- | --- | --- |
| jf_tebukuro | 348 Hz | af_sarah | 219 Hz |
| jf_alpha | 282 Hz | af_heart | 216 Hz |
| jf_nezumi | 247 Hz | af_jessica | 216 Hz |
| jf_gongitsune | 239 Hz | bf_isabella | 214 Hz |
| bf_alice | 223 Hz | af_bella | 208 Hz |

## Pronunciation

Add `"say_as"` to a line, spelled the way it should sound; the caption still shows `say`. For a word that comes up in every
script, add it to `say_as` in `config.json`, for example `{"SQL": "sequel"}`.

## Limits

English only. Kokoro is bright and quick but cannot really shout, laugh or gasp. Do not clone a real voice actress.
