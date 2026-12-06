# News Image — Sunday 6 December 2026

[![News Image 6 December 2026](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![Rank](https://make.fun/badge/news-image-20261206/firlifirrizqi/news-image-6des-2026/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![Reward](https://make.fun/badge/news-image-20261206/firlifirrizqi/news-image-6des-2026/reward.svg)](https://make.fun/bounty/news-image-20261206)

One 1024×1024 broadsheet summing up Sunday 6 December 2026: 40 numbered
stories across 11 regions — 3 lead cards, 10 pictured cards and 27 one-line
items — with a world map, a "day in UTC" strip, status badges
(CONFIRMED / OFFICIAL / REPORTED / CLAIM / DUE) and a DATE CHECK box that
keeps 5 December events and not-yet-known results out of the day's cards.
Items scheduled for 6 December but not yet decided at this early edition are
labelled DUE, never written as results.

## How it runs

`main.py` (Python 3, standard library only, no network, no clock) validates
the bundled `entry.png` — PNG header, ≤1 MiB, ≤1024×1024, SHA-256 checksum —
then copies it atomically to `/output/entry.png`. Two runs write identical
bytes.

`draw_news6des_v1.py` is the original PIL renderer that produced
`entry.png`; it is kept in the repo for transparency and is not needed at
grading time.

## Sources

Stories are attributed on the image itself (Reuters, Al Jazeera, AP, PIB,
Chess.com, Kyiv Independent, TRT World, Sky Sports and others). Original
drawings, not photographs.
