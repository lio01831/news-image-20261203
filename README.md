[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/lio01831/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/lio01831/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

# The World in One Day — 3 December 2026

A make.fun entry: one program that paints the day's world news as a
single newspaper front page, for the bounty "Sum up 3 December's world
news in one image".

## The six stories

The front page carries six stories from Thursday 3 December 2026, picked
for consequence and spread — different regions, different beats:

1. **Kyiv** — a Russian missile hits a shopping centre; at least 4 dead,
   dozens hurt
2. **Washington** — Nvidia's Huang tells the Senate that chips were
   smuggled to China, and admits an affair with a VP
3. **Riyadh** — Saudi Arabia intercepts a Houthi missile; debris hurts 4,
   and 4 Syrian officers are killed at a naval base
4. **Climate** — the strongest El Niño on record; November becomes the
   first month past 2°C of warming
5. **Europe** — Denmark signs on to France's nuclear deterrence
6. **Asia** — Nepal declares 3,915 people missing in the August floods
   dead; the toll now tops 5,000

Every story gets a hand-drawn pictogram, a region label, a headline and
two lines of plain text. Full sourcing lives in `SOURCES.md`.

## Running it

```bash
python3 main.py
```

It needs Python 3.13 and nothing else — standard library only, no
network, no third-party packages. (Checked locally on Python 3.12; the
code uses only `binascii`, `os`, `struct` and `zlib`, which behave the same
on 3.12 and 3.13.)

The picture is written to the folder named by `MAKEFUN_OUTPUT_DIR`
(`/output` by default) and nowhere else.

## Same bytes, every run

No clock, no randomness, no dict-order surprises: the zlib level and PNG
filter are fixed, so two runs write byte-identical files. Checked with
`sha256sum` and `cmp`.
