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

## The scenes style

The default for every subject (`"style"` in `config.json`): a chain of shots with new framings, places, moving objects and quick transitions.
Why it works: [strategies/motion.md](../strategies/motion.md). `"style": "cards"` in a script or reel gives the older look, one host under one card.

Beats with only a `card` get their shots automatically: her face for hooks and reactions, then beside the card. Write `shots` yourself for
the hook, the main example and the ending, where objects should act out the sentence. A whole reel written by hand: [examples/lottery/script.json](../examples/lottery/script.json).

```json
{"who": "lead", "say": "You're not a millionaire.", "keys": ["not"], "shots": [
  {"look": "close", "place": "shop", "enter": "whip"},
  {"at": "millionaire", "look": "right", "show": [{"type": "stamp", "lines": ["NOT A", "MILLIONAIRE"]}]}]}
```

| Beat field | Meaning |
| --- | --- |
| `shots` | In order. The first starts with the beat, the others when the voice says `at` |
| `keys` | Caption words to colour. Numbers always are |
| `hold` | Extra seconds of silence after the line, for a quiz |

| Shot field | Values |
| --- | --- |
| `at` | A word of the line, as written in `say`. Needed from the second shot on |
| `look` | `close` (default), `mid`, `left`, `right`, `peek`, `duo`, `none` |
| `enter` | `cut` (default), `blur`, `whip`, `zoom` |
| `place` | `shop`, `bedroom`, `classroom`, `tech`, `paper`, `burst`. Stays until changed |
| `move` | `push` or `pull`: a slow camera move |
| `mood`, `who` | Only for this shot. In a `duo`, `other` is the mood of the one who is silent |
| `show` | A list of things, or `"keep"` for the ones already there |
| `reveal` | `true` shows the quiz answer |

| Thing | Fields |
| --- | --- |
| `headline` | `lines` (2). In front of her, for the first shot |
| `ticket` | `title`, `numbers`, `value`, `small`, `mark`? (the word that highlights `small`) |
| `stamp`, `sticker` | `lines` |
| `calendar` | `title`, `to`: counts up from 1 |
| `sum` | `lines`, appearing one by one; the last is the result |
| `coins` | `left`, `right`: each `value`, `label`; `scale` of the right one at the word `at`; `first`: size of both before that |
| `quiz` | `question`, `options` (3), `answer` (0, 1 or 2) |
| `bars` | `title`, `values`, `first`, `last` |
| `count` | `label`, `from`, `to`: rolls to the number. `sign`: `$` (default) or `₹`, which also groups digits the Indian way (₹12,34,567) |
| Any card type below | The same fields as the card. Items appear when she says them |

`"places": ["tech", "classroom"]` in the script or a reel sets the places the automatic shots take turns with. Without it they use `paper`.

The coverage check reads the words in `shots` as well as in `card`. A reel that comes from no PDF has nothing to cover: use `./reels build`, then `./reels render-one`.

## visual.json

What diagrams, scans and handwriting say, one fact per string, keyed by the id marked READ BY EYE in `units.md`. Each string becomes
a point of its own (`p2-f1.1`, `p2-f1.2`) that the script must cover. `[]` means decorative.

```json
{"p2-f1": ["Client sends ClientHello to the server", "Server replies with its certificate"], "p4-f1": []}
```
