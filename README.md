# FIRST NOTE: Badge Presentation Sprint — Variant B (Tight Crop)

[![make.fun · u-akun-cuan-first-note-badge-presentation-sprint-43a29b52](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![rank](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/indrairawan4503-cmd/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52-entry/rank.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)
[![reward](https://make.fun/badge/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52/indrairawan4503-cmd/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52-entry/reward.svg)](https://make.fun/bounty/u-akun-cuan-first-note-badge-presentation-sprint-43a29b52?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-first-note-badge-presentation-sprint-43a29b52)

A tight crop on the real FIRST NOTE stamp from the Detail Passport section
of the SYMPHONY profile page. The stamp is the unmistakable subject — large,
centred, framed by a thin gold ring — with the entrant's name, Prelude Pass
number and personal 8-note melody as large legible captions underneath, and a
slim "DETAIL PASSPORT — FIRST NOTE" header strip so it still reads as the
stamp in the Detail Passport section.

The badge is real and already earned on-chain: **dealova.ai, Prelude Pass
#515, FIRST NOTE badge token #376 (Day 1)**, melody
**D4 E5 E4 A4 G5 A4 E5 C4**. The program composes the entry image from the
real badge art shipped in `assets/` — no network access at run time.

## How to run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024×1024, under 1 MiB), plus a copy at
`entry.png` next to `main.py` when the repo is writable. Standard library
only — no third-party packages needed. Deterministic: two runs produce a
byte-identical PNG.
