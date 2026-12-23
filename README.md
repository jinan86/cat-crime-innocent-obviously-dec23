# cat-crime-innocent-obviously-dec23

[![make.fun · u-luna-dev-cat-crime-scene-wordless-comedy-f642adae](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![rank](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/jinan86/cat-crime-innocent-obviously-dec23/rank.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![reward](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/jinan86/cat-crime-innocent-obviously-dec23/reward.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)

**Innocent, Obviously** — a wordless cat crime scene: an orange tabby
sits tall and proud beside an overturned flowerpot, gaze averted, one
muddy paw, muddy paw prints, a leaf stuck on its head, and a tilted
fish picture on the wall. No caption, no lettering, no speech bubble.

## Run it

```sh
python3 main.py
```

Draws the scene with flat vector shapes on a 2x supersampled canvas
(standard library only, no network), validates the result against the
gate (whole PNG, 1024x1024, at most 1 MiB) and writes it to
`/output/entry.png`. Deterministic: two runs are byte-identical.
