[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/velour-willow471/world-today-news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/velour-willow471/world-today-news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# The World Today — Sunday, 6 December 2026

A newspaper front page that sums up the world news of Sunday
6 December 2026 in one image. Entry for the make.fun competition
[`news-image-20261206`](https://make.fun/bounty/news-image-20261206) ("Sum up 6 December's world news in one image").

## What the image shows

Four verified stories from 6 December 2026, each with its own drawn
scene, headline and sub-headline:

1. **UNITED STATES — Hasan executed by firing squad.**
   Former Army major Nidal Hasan was put to death at Fort Hood,
   Texas, at 1:17 PM: the first US military execution since 1961
   and the first by firing squad since World War II.
2. **PAKISTAN — Eight hostages dead at Reko Diq.**
   All seven gunmen were killed at Barrick's Reko Diq copper-gold
   mine in Balochistan; an Australian and two South Africans are
   among the eight hostages killed.
3. **UKRAINE — 600,000 Russian troops killed.**
   MI6 chief Blaise Metreweli told the Doha Forum that more than
   600,000 Russian troops have been killed in Ukraine, part of
   1.6 million Russian casualties in all.
4. **YEMEN / SAUDI ARABIA — Coalition strikes as Houthis threaten Riyadh.**
   The Saudi-led coalition launched a "decisive military response"
   in Yemen; the Houthis warned Saudi airspace is unsafe and named
   Al Faisaliah Tower and Aramco's Riyadh headquarters as targets.

Every story was checked against at least two independent sources
before it was drawn; see HANDOFF.md in the build notes for the
source list and the date notes (all four stories broke late on
Saturday 5 December in US time and led the 6 December morning news
in Europe and Asia).

## How to run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`main.py` is pure Python 3 standard library (no network, no fonts on
disk, no third-party packages). It draws the page with a 5x7 bitmap
font defined in the file and encodes the PNG by hand. The output is
`out/entry.png`: 1024x1024, about 20 KB, byte-identical on every run
(verified: two runs produced the same SHA-256).

## Files

- `main.py` — the entry program (the only code file)
- `README.md` — this file
- `entry.png` — a locally rendered copy of the image the program writes
- `LICENSE` — MIT License, as shipped in the competition kit
