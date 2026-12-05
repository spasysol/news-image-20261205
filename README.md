# news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/spasysol/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/spasysol/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A one-page newspaper front page for Saturday 5 December 2026, drawn entirely in Python stdlib: the World Cup draw leads 39 stories across 12 regions, with 13 drawn scenes, a pinned world map, a UTC timeline and a source and confidence mark on every story.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
```

Writes `out/entry.png` (1024×1024, under 1 MiB, byte-identical on repeat runs). No network, no external fonts or images: `main.py` (Python 3 standard library only) builds the PNG with its own raster canvas, an embedded 5×7 bitmap font, and its own PNG writer.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
