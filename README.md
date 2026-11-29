# The World in One Day — Saturday 28 November 2026

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/satscribe-dev/makefun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/satscribe-dev/makefun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)


Entry for make.fun `news-image-20261128`: one deterministic image summing up
the world's news of Saturday 28 November 2026.

## What it is

`main.py` (Python 3.13, standard library only) renders a 1024x1024 broadsheet
from `data/news.json`: 37 dated stories across 10 regions, a world map with
pins, a timeline of the day, and the day in figures. No network, no clock,
no randomness, no model calls — all news is baked in as data. Two runs write
identical bytes.

## Run it

```
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (PNG, at most 1 MiB, at most 1024x1024).

## Sources

Stories verified against AP / Reuters / UN / official statements as reported
on 28 November 2026. Claims that could not be independently verified are
attributed, not asserted. Items that happened on 26/27 November but were
reported on 28 November are marked with their true date. No Brent crude
price is shown: sources disagreed on it.

## License

MIT. See LICENSE.
