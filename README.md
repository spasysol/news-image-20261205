# The World in One Day — Saturday 5 December 2026

A newspaper front page drawn entirely in code. `main.py` (Python 3 standard
library only) builds a 1024×1024 PNG with its own raster canvas, an embedded
5×7 bitmap font, and its own PNG writer (zlib + struct) — no network, no
external fonts or images.

The page sums up Saturday 5 December 2026: the World Cup draw in Washington
leads, with 12 more drawn scenes (Ukraine, Gaza, climate, markets, AI, space,
a winter storm, parliaments, flu season, Red Sea shipping, energy and awards
season), a world map with 13 numbered pins and a pin guide, a UTC timeline,
a statistics strip, and a one-line index taking the story count to 39 across
12 regions. Every story carries a source outlet and a confidence mark
(OFFICIAL / CONFIRMED / REPORTED / CLAIM); the footer date-check strip says
the page was built on 5 Dec 2026 at 01:45 UTC from reports filed 4–5 Dec, and
that no casualty figures or vote counts are asserted where not verified.

Run: `MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py` — writes `out/entry.png`
(1024×1024, under 1 MiB, byte-identical on repeat runs).
