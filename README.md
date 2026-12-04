# Friday, 4 December 2026 — in one image

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/mehrshad22020/news-image-makefun/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/mehrshad22020/news-image-makefun/reward.svg)](https://make.fun/bounty/news-image-20261204)

A newspaper front page summing up the world's news of **Friday, 4 December
2026**: five stories that defined the day, plus an "Also today" strip.

## The stories

1. **Nvidia chief admits AI chips were smuggled into China** — Jensen Huang,
   under oath to the U.S. Senate, says he now believes computers carrying
   Nvidia AI chips reached China, reversing years of denials.
   *(Reuters, AP, Wall Street Journal)*
2. **Kyiv marks a day of mourning** — the capital mourns the victims of
   Russian strikes on the Obolon shopping centre, which killed four.
   *(Reuters)*
3. **El Niño peaks as Canada drops its 2030 goal** — the strongest El Niño on
   record brings the hottest November ever, past 2.05 °C above
   pre-industrial levels, as Canada admits it will miss its 2030 target.
   *(WMO, Copernicus, AP)*
4. **India passes a 33% women's quota** — Parliament reserves a third of
   seats for women and expands the Lok Sabha to 850 seats, aiming for the
   2029 election. *(The Hindu BusinessLine)*
5. **Nepal's flood toll rises to 5,366** — Kathmandu declares 3,915 people
   missing since August's glacial floods dead, the country's worst disaster
   since the 2015 earthquake. *(AFP, BBC, CNN)*

Also today: storm floods thousands of shelters in Gaza; a magnitude 5.5
quake hits Turkey's Çorum province; Gukesh draws Game 7 of the world chess
title match in Geneva.

## How it works

`render.py` draws the front page with Pillow (Liberation/DejaVu fonts) and
writes `entry.png` (1024×1024, under 1 MiB). `main.py` is the entrypoint the
grader runs: it is standard-library only and simply copies `entry.png` to
`/output/entry.png`, so both runs write identical bytes.

```sh
python3 render.py entry.png            # redraw the front page (needs Pillow)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py   # run the entrypoint
```

## License

MIT — see [LICENSE](LICENSE).
