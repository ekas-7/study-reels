# Script format

`work/<name>/script.json` is the only file written by hand (or by Claude). A finished one: [examples/https-notes/script.json](../examples/https-notes/script.json).

```json
{"title": "How HTTPS keeps you safe", "host": "midori", "partner": "hana", "voices": "anime",
 "reels": [
   {"id": "01", "title": "What HTTPS promises", "beats": [
     {"who": "partner", "say": "Look, a padlock! This site is totally honest!", "mood": "happy",
      "card": {"type": "title", "text": "Padlock = **honest** site?"}, "covers": []},
     {"who": "lead", "say": "Nope. The padlock does not mean a site is honest.", "mood": "idle",
      "card": {"type": "title", "text": "The padlock is **not** a promise"}, "covers": ["p1-u9"]}]}]}
```

`host`, `partner` and `voices` are optional and can also be set inside one reel. Without them, `config.json` decides. Use `"voices": "cast"` so each host keeps her own voice in every pairing.
Reel ids are two digits, in order. `"series_bars": true` in `config.json` shows bars at the top of the video that count them; it is off, because
a new viewer should not feel they missed something.

## Beats

| Field | Meaning |
| --- | --- |
| `say` | The spoken line, and its caption |
| `who` | `lead` (default) or `partner`. She takes over the screen, with her own voice and caption colour |
| `say_as` | How to pronounce it, when the voice would stumble |
| `mood` | `idle`, `happy`, `thinking`, `working`, `worried`, `patted` (surprised) or `sleepy` |
| `card` | What the card shows. Leave it out to keep the last one. The first beat needs one |
| `covers` | Ids of the points this beat teaches, from `units.md` |

## Cards

`**word**` highlights. Items appear when the voice reaches them.

| Type | Fields | Keep to |
| --- | --- | --- |
| `title` | `text`, `sub`? | 7 words |
| `points`, `steps` | `title`?, `items` | 4 items, 7 words each |
| `number` | `value`, `label` | 6 characters |
| `define` | `term`, `text` | 14 words |
| `formula` | `text`, `legend`? (list) | 3 legend lines |
| `compare` | `left`, `right`: each `title`, `items` | 2 items a side |
| `table` | `title`?, `head`, `rows` | 3 columns, 4 rows |
| `figure` | `src` such as `figures/p02-1.png` or your own `charts/name.png`, `caption`? | Readable on a phone |

## visual.json

What diagrams, scans and handwriting say, one fact per string, keyed by the id marked READ BY EYE in `units.md`. Each string becomes
a point of its own (`p2-f1.1`, `p2-f1.2`) that the script must cover. `[]` means decorative.

```json
{"p2-f1": ["Client sends ClientHello to the server", "Server replies with its certificate"], "p4-f1": []}
```
