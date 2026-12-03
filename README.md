# The World in One Day — 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/SARIP-afk/news-image-20261203-entry/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/SARIP-afk/news-image-20261203-entry/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A Make.fun entry for the
[news-image-20261203](https://make.fun/bounty/news-image-20261203)
bounty: sum up 3 December 2026 world news in one image.

`main.py` (pure Python standard library, no Pillow/numpy) draws a
1024x1024 newspaper front page — masthead, one hero story, four story
panels and a bottom strip — and writes `entry.png` to
`MAKEFUN_OUTPUT_DIR`.

## Stories: 6 heroes + 2 also

- HERO — Kim's red-carpet visit: Xi Jinping welcomes Kim Jong Un for his
  first state visit to China; the two pledge deeper ties.
- Trump urges Congress to approve a $1.5 trillion military budget,
  claiming China spends $4tn+.
- Warren Buffett dies at 96; tributes pour in for the investor who built
  Berkshire into a $1.2tn empire.
- Rubio warns at NATO that the Ukraine war could spill over, with
  "almost unimaginable" dangers.
- Russian strikes kill at least 17 in Kyiv and other cities; Ukraine
  pleads for Patriot missiles awaiting US approval.
- Israel razes six settler outposts in a rare West Bank crackdown.
- ALSO: Germany plans a 6.7bn-euro space-defence package; Nvidia chief
  quizzed on Capitol Hill over AI chips in China.

Every claim is sourced in FACTS.md and re-audited from scratch in
AUDIT.md. Two lookalike stories were caught and excluded during research:
the Peru candidate shooting and the US immigration pause are December
2025 stories, not 2026.

## Run

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Deterministic: two runs write byte-identical `entry.png`
(sha256 `0b88002ea63577011df3a3d774a17944483c18e400b29e33dec8b24335e98a38`,
17,725 bytes).
