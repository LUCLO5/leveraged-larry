# Leveraged Larry

**Bad money decisions, so you don't have to.**

Leveraged Larry ([@leveragedlarry](https://www.youtube.com/@leveragedlarry)) is a goofy animated Shorts/Reels channel that teaches trading, accounting and statistics: finance for dummies, starring the worst trader alive. This repo is the whole studio. It covers ideas, research data, animation, AI voiceover and automation.

![banner](brand/Leveraged_Larry_YouTube_banner.png)

## What's inside

| Path | What it does |
| --- | --- |
| `studio/` | The animation engine (`larry.py`), the renderer (`runner.py`), every episode, the voiceover scripts (`scripts.py`) and the one-command pipeline (`make.py`) |
| `tools/idea_generator.py` | Ranks episode ideas from the dictionaries, the history database, news hits and the backlog |
| `tools/news_screener.py` | Scans finance news feeds (SEC, Federal Reserve, MarketWatch) for headlines that make good explainers and adds them to the backlog |
| `tools/history_screener.py` | Finds famous market events with upcoming anniversaries, or by tag (fraud, bubble, leverage...) |
| `data/finance_dictionary.json` | Finance-for-dummies terms (backtesting, overfitting, survivorship bias, cash flow...) with a "Larry angle" for each |
| `data/technical_dictionary.json` | Technical-analysis terms (SMA, EMA, WMA, RSI, MACD, swing trading...) |
| `data/history.json` | Historical events from tulip mania to SVB, with facts, lessons and hooks |
| `data/backlog.json` | The episode queue |
| `automation/EPISODE_GUIDE.md` | How to write a new episode |
| `automation/SCHEDULED_TASK.md` | The prompt for a scheduled Claude task that makes and queues the next episode |
| `.github/workflows/screeners.yml` | A GitHub Action that runs both screeners daily and commits new ideas to the backlog |
| `brand/` | Profile picture, YouTube banner, X header |

## Episodes so far

1. 100x leverage: $10,000 into $11
2. Enron
3. WorldCom
4. Kelly criterion
5. 2008
6. Simpson's paradox
7. Gambler's fallacy
8. Prop firms: the tollbooth

## Quick start

```bash
./setup.sh                      # Python packages, Kokoro voice model, Poppins font (also needs ffmpeg + cairo)
cd studio
python3 make.py ep4             # voice + render + mix one episode
python3 make.py all             # every episode in scripts.py
python3 kelly.py stills 2:4.0   # preview a frame (scene 2, 4 seconds in)
```

Output lands in `studio/<Episode>/`: `<Episode>.mp4` without voice and `<Episode>_VO.mp4` with voice, 1080×1920 at 30 fps, loudness-normalized for Shorts.

Voices come from [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M), an open-source text-to-speech model that runs locally. Change voices, speed and pitch in `VOICES` at the top of `studio/voiceover.py`.

## Daily loop

1. The GitHub Action refreshes `data/backlog.json` every morning.
2. A scheduled Claude task (`automation/SCHEDULED_TASK.md`) picks the top idea, researches it, writes the episode, renders it and queues it as a draft post.
3. You approve the draft.

## License

Source-available under the [PolyForm Noncommercial License 1.0.0](LICENSE.md). It's free for personal, educational and nonprofit use. **Commercial use needs a paid license**; see [COMMERCIAL.md](COMMERCIAL.md).

Required Notice: Copyright (c) 2026 Lucian Lonsdale (https://github.com/LUCLO5)

*Education and entertainment only. Not financial advice.*
