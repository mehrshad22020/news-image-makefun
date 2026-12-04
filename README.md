# Friday, 4 December 2026 — in one image

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/mehrshad22020/news-image-makefun/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/mehrshad22020/news-image-makefun/reward.svg)](https://make.fun/bounty/news-image-20261204)

A newspaper front page summing up the world's news of **Friday, 4 December
2026**: one lead story, a world map marking where the news happened, and
20 more stories in a grid — each with a region tag, a drawn scene and a
"Why it matters" line — plus an "Also today" strip. 21 stories in all,
every fact checked against live reporting of 4 December 2026. The
date-check box on the page confirms the day: Friday, 4 December 2026,
day 338 of 2026.

## The lead story

**Nvidia chief admits AI chips were smuggled into China** — Jensen Huang,
under oath to the U.S. Senate, says he now believes computers carrying
Nvidia AI chips reached China, reversing years of denials. Trump defended
him a day later.
*(Reuters, AP, Wall Street Journal — testimony 3 Dec, reported 4 Dec)*

## The 20 grid stories

1. **Kyiv mourns 13 killed in 2 days** — a day of mourning as daylight
   strikes hit a mall, the opera and homes. *(Reuters, AP)*
2. **Blast kills five at Sarov centre** — a gunpowder charge blew up at
   Russia's secret nuclear-arms lab; no radiation leaked.
   *(Wall Street Journal, CNN, AP)*
3. **Record El Niño; November +2.05°C** — the first month ever above 2°C;
   the WMO warns of food crises. *(WMO, Copernicus)*
4. **Carney drops 2030 climate target** — Ottawa admits a ~25% cut, not
   40–45%, and pivots to big projects. *(AP, BBC)*
5. **Parliament clears 33% quota** — the Lok Sabha grows to 850 seats;
   the women's quota aims for 2029. *(PTI, TBS News)*
6. **Flood toll reaches 5,366** — 3,915 missing from August floods
   declared dead; certificates follow. *(AFP, BBC, CNN)*
7. **Storm floods 20,000 tents** — a boy, 5, drowns as winter rain swamps
   camps holding 1.4 million people. *(UN News, ABC News, CARE)*
8. **M5.5 quake shakes Çorum** — no deaths, but houses damaged on a
   dangerous fault. *(AFAD, Reuters)*
9. **Papua unrest toll reaches 62** — riots after a dormitory arson and
   false reports; 11,000 flee. *(AP, The Guardian)*
10. **Lagarde elected next WEF chair** — the outgoing ECB chief takes
    Davos in March, pending ethics clearance. *(Reuters, Wall Street Journal)*
11. **Rebels hold Luvungi** — Kabila's FRN takes Luvungi, eyes Uvira;
    6,000 flee. *(Reuters, AP)*
12. **Syria navy chief killed in strike** — a Houthi strike kills four
    Syrian officers at a Saudi base. *(AP, Reuters)*
13. **Trump–Putin diesel deal dies** — a tanker turns back after three
    weeks at sea; the waiver is dead. *(Reuters)*
14. **US jobs fall 6,000 in November** — the weak reading lands days
    before the Fed's rate decision. *(BBC)*
15. **Poverty hits record 5.6M** — the highest in 20 years in Europe's
    second-largest economy. *(AP)*
16. **California storm kills 3** — mud, rescues, a closed border crossing
    as the storm hits Tijuana. *(AP)*
17. **Iraq PM calls for disarmament** — Al-Zaidi takes on militias and
    corruption — a cleric backs him. *(Reuters)*
18. **Game 8 drawn; Sindarov leads** — Gukesh can't break through;
    Sindarov leads 5–3, Game 9 today. *(Chess.com, Lichess)*
19. **EU tightens visas for Russians** — security fears tighten travel as
    the war in Ukraine grinds on. *(Paris Times)*
20. **Nasdaq settles SEC case for $8M** — the exchange settles claims
    over microcap IPOs. *(LA Post)*

Also today: Wall Street to launch all-night share trading; Tiger Woods
returns at the Hero World Challenge; 23 world records fall in four days
at the short-course swimming worlds; Gaia telescope unveils thousands of
exoplanet candidates.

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
