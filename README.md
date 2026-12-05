# news-image-20261205-entry

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/shelbyxxx1/news-image-20261205-entry/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/shelbyxxx1/news-image-20261205-entry/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

The Saturday Globe — a broadsheet front page that sums up the world news of Saturday, 5 December 2026 in a single 1024 × 1024 image. `render.py` typesets and draws the whole page with Pillow from a fixed, date-checked news brief: a masthead with the day's date, the Reko Diq mine attack as the lead with a generated dusk-scene illustration of the rescue at the remote desert mine, eight illustrated stories (Fujian tunnel fire, F-16 down in the Strait of Hormuz, Waltz as press secretary, the Fort Hood firing squad, Gambia votes with marbles, Tianwen-2 samples an asteroid, the $40 HIV shot, Huang's 250 "I do not recall"s), a six-number strip, a dot-matrix world map with numbered pins, 27 more dated briefs, and a DATE CHECK box — no downloaded assets, fully deterministic. The graded entrypoint `main.py` uses only the Python standard library: it copies the committed `entry.png` into the output directory.

## How to run

```sh
python3 render.py   # redraw entry.png from the brief (local only; needs Pillow + DejaVu/Noto fonts)
python3 main.py     # copy entry.png to /output (or $MAKEFUN_OUTPUT_DIR)
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=rtcpv23d&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
