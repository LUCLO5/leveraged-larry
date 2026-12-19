# How to write a Leveraged Larry episode

Every episode is one Python file in `studio/` plus one entry in `studio/scripts.py`. `make.py` does the rest: voice, timing, render, sound, mix.

## 1. Pick the topic

```bash
python3 tools/idea_generator.py --next
```

Look the item up in `data/backlog.json`. Its `term` points into `data/finance_dictionary.json` or `data/technical_dictionary.json`, its `ref` into `data/history.json`, and a news item carries `source`.

## 2. Plan 6–8 scenes (about 35–50 seconds)

| Scene | Job | Length |
| --- | --- | --- |
| 0 | **Hook.** A shocking number or a dumb Larry move in the first 2 seconds | 4–4.5s |
| 1–2 | Set up the concept, Larry confidently wrong | 5–6.5s each |
| 3–4 | The twist or the math, shown visually | 5–8s each |
| 5 | The real lesson in one line | 5.5–6s |
| last | End card: one-line rule + "Follow so you don't become Larry" | 4s |

Style rules:

- Captions at the top (y ≈ 380–700), Larry standing on the floor (feet at y = 1560), small notes at y ≈ 1700. Keep the right edge and the bottom 250 px clear for the Shorts UI.
- Every caption pops in (`pop(t, start)`). Add a `shake` on the punchline.
- Colors: green = gains / correct, red = losses / wrong, yellow = emphasis.
- One idea per scene. If a caption needs more than ~7 words, split it.
- Avoid glyphs Poppins lacks (→ ≈ −). Use `-`, `~`, "so".

## 3. Write `studio/<name>.py`

Copy the shape of `simpson.py` or `gambler.py`:

```python
from larry import W, H, WHITE, YEL, GRN, RED, BLK, GREY, clamp, ease_out, pop, shake, font, caption, rrect, larry, bg
import runner

SCENES = [4.5, 5.5, 6.0, 6.0, 6.5, 6.0, 4.0]       # seconds; make.py stretches any scene the voice needs

def s0(ctx, t):                                   # t = seconds since the scene started
    bg(ctx); shake(ctx, t, 1.6, 26)
    caption(ctx, [("HOOK LINE ", WHITE), ("$NUMBER", RED)], 400, 76, pop(t, 0.0))
    larry(ctx, 300, 1560, 1.0, t, mouth="grin", arm_l=(-0.8, 0.5), arm_r=(1.1, -0.6))
...
EV = [(0, 0, "pop"), (0, 1.6, "bonk"), ...]        # (scene, time, sound): pop thud bonk ding crash slide up magic alarm coin trombone

if __name__ == "__main__":
    runner.run("Leveraged_Larry_ep8_Topic", "LEVERAGED LARRY  ep. 8  ·  TOPIC", SCENES, [s0, s1, ...], EV,
               [((4, 3.3), (5, 2.5))])            # optional: mute the beat between these (scene, time) points
```

Larry options: `mouth` = smile | grin | O | sad; `eyes` (1.0 normal, 1.4 shocked); `sweat=True`; `glasses=True`; `rot` (falling); `calc="$11"`; `item=<draw fn>` for a prop in his right hand. Other characters: pass `suit=`, `hair=`, `tie=`, `long_hair=True` (Linda is in `simpson.py`, the auditor in `enron.py`).

Helpers you can reuse: `bill` (falling cash), `sparkle`, `box` and `doc` (in `enron.py`), `house` (in `crisis2008.py`), `coin` (in `kelly.py`), `wheel` (in `gambler.py`).

## 4. Add the voiceover to `studio/scripts.py`

One list of `(voice, text)` per scene, same count as `SCENES`. Voices: `N` narrator, `L` Larry, `A` auditor/banker, `D` Linda. Write numbers as words ("seven hundred thousand dollars"), keep each scene's lines to roughly 2.5 words per second of scene, and use "!" for energy.

## 5. Check, then render

```bash
cd studio
python3 <name>.py stills 0:3.0 2:4.0 4:5.0     # look at the busiest moments first
python3 make.py ep8                            # voice + render + mix
```

This writes `studio/<Name>/<Name>.mp4` (no voice) and `<Name>_VO.mp4` (voiced, loudness-normalized for Shorts/Reels).

## Accuracy and safety

- Every number on screen must come from a source you opened. Put the source link in the post description.
- Don't draw real people. Describe what happened, using the public record, and don't accuse anyone of more than courts or regulators found.
- Current events: explain the concept the headline illustrates; don't predict prices or tell viewers what to buy.
- Every description ends with: "Education and entertainment only. Not financial advice."
