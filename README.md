# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/rismzz/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/rismzz/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A dense one-day broadsheet summing up Thursday 3 December 2026's world news in a single 1024×1024 image: giant date masthead, lead story (GTA VI rolls out worldwide), a day-in-order UTC strip, 4 sections × 17 verified stories, a markets ticker and a visible DATE CHECK line. **Early edition built 00:30 UTC** from stories verified at that hour; a full-day rebuild replaces it before entries close.

## Run it

```sh
python3 render_frontpage.py
python3 main.py
```

`render_frontpage.py` draws the broadsheet from `stories.json` with Pillow (deterministic, stdlib + Pillow, no network). `main.py` verifies `entry.png` (PNG magic, IHDR, 1024×1024, ≤ 1 MiB) and copies it byte-for-byte to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`).

---

<sub>Entered on [make.fun](https://make.fun/?ref=aa4mcy45&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
