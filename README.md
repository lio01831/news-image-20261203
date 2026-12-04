[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/lio01831/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/lio01831/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

# The World in One Day — 3 December 2026

Entry program for the make.fun bounty "Sum up 3 December's world news in
one image".

## What it does

`main.py` draws a 1024×1024 newspaper-style front page and writes it as a
PNG. The page is titled **"THE WORLD IN ONE DAY — THURSDAY, 3 DECEMBER
2026"** and sums up six of the day's most consequential stories, across
regions and fields:

1. **Kyiv mall hit by missile** — Russian missile strikes a shopping center
   in Kyiv; at least 4 killed, dozens hurt (Europe / war)
2. **Huang admits chip smuggling** — Nvidia chief tells the Senate chips
   were smuggled to China; admits an affair with a VP (US / tech)
3. **Houthi missile hits Riyadh** — Saudi Arabia intercepts the missile;
   debris hurts 4; 4 Syrian officers killed at a base (Middle East /
   conflict)
4. **Strongest El Niño on record** — WMO: strongest since 1950; November
   was the first month above 2°C of warming (climate)
5. **Denmark joins nuclear shield** — Denmark signs on to France's nuclear
   deterrence pact with Macron (Europe / security)
6. **Nepal declares 3,915 flood dead** — missing from the August floods
   declared dead; toll now tops 5,000 (Asia / disaster)

Each story is a card with a hand-drawn icon, a region tag, a headline and two
lines of plain factual text. Sources for every story are recorded in
`SOURCES.md`.

## How to run

```bash
python3 main.py
```

Requirements: **Python 3.13, standard library only** — no third-party
packages, no network access. (Verified locally with Python 3.12; the code
uses only `binascii`, `os`, `struct` and `zlib`, all stable across
3.12/3.13.)

Output: `entry.png` in the directory given by `MAKEFUN_OUTPUT_DIR`
(default `/output`) — the program writes only there, never next to itself.

## Determinism

The program is fully deterministic: no timestamps, no randomness, no
dict-order dependence, fixed zlib compression level and PNG filter. Running
it twice produces byte-identical files (verified with `sha256sum` + `cmp`).
