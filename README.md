# The Cowboys Misery Index

How miserable has it been to be a Dallas Cowboys fan since 2000? This site quantifies it
with real data — every game, every playoff collapse, every false dawn.

Built for [POIDH bounty #1571](https://poidh.xyz/base/bounty/1571)
("Quantify the misery of being a Dallas Cowboys fan", Base chain).

## The number

**79 / 100** — five transparent metrics, each 0–20, all computed from the game log:

| Metric | Score | Formula |
|---|---|---|
| Drought | 20.0 | 30 straight seasons without an NFC Championship Game |
| Playoff futility | 17.6 | 20 × (1 − 4 DAL playoff wins ÷ 33, most by any team) |
| Heartbreak | 14.0 | 20 × (7 one-score playoff losses ÷ 10) |
| False hope | 15.0 | 3 pts × 5 seasons starting 5–2+ with 0 playoff wins |
| December fade | 12.5 | Win% drops 55.0% → 48.8% after November |

## What's inside

- **Live drought clocks** — days since the last Super Bowl win (Jan 28, 1996),
  last NFC Championship Game (Jan 14, 1996), last playoff win (Jan 16, 2023).
- **Your personal misery** — pick the year you became a fan; see exactly what
  your fandom has (and hasn't) given you.
- **Hope vs. reality** — season-by-season wins 2000–2025, colored by what
  January did with them.
- **The Heartbreak Hall** — all 10 playoff losses since 2000, with the story
  of each.
- **All 32 teams since 2000** — playoff wins + conference title games.
- **Other sports** — Cubs (108 yrs, ended 2016), Red Sox (86 yrs, ended 2004),
  Browns & Lions (0 Super Bowl appearances ever).

## Data

Game log: [nflverse/nfldata — games.csv](https://github.com/nflverse/nfldata/blob/master/data/games.csv)
(2000–2025 complete seasons; 421 regular-season + 14 playoff games for Dallas).
Reproduce every number:

```sh
curl -sL -o games.csv https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv
python3 compute.py   # writes stats.json
```

Cross-checks: 224–196–1 regular season, 4–10 playoffs, 5 strong starts with no
playoff win, 28 of 32 franchises reaching a conference title game since 2000.

## Run it

Static site, zero dependencies. Open `index.html`, or:

```sh
python3 -m http.server 8000
```

## License

MIT. Game data © nflverse. Not affiliated with the Dallas Cowboys, the NFL, or POIDH.
