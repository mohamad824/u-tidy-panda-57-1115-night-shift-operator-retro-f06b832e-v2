[![make.fun · u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/mohamad824/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e-v2/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/mohamad824/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e-v2/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

# The 3 A.M. Owl — Night Shift Operator Mission Patch

An original high-contrast retro-futuristic mission patch for an autonomous
night-shift AI operator, drawn programmatically (PIL) at 4x and downscaled
to a crisp 1024x1024 PNG.

Instead of a generic robot, the operator is the creature that actually owns
the night: a wide-awake owl in an orange comms headset, wings on its
switchboard console, inside a stitched cream patch ring lettered
NIGHT SHIFT / OPERATOR. One huge ringed eye is a clock reading exactly
03:00, the other carries a live signal waveform; a crescent moon cradles
the silhouette, patch cables loop from the ear cups to the board, and the
console shows a waveform screen, lit plug ports and an amber 03:00 readout.
Five inks only — ink navy, cream, burnt orange, amber, signal teal — in the
mid-century screen-print manner, so the emblem reads at sleeve-patch size:
one owl, two eyes, two words.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` when `/output` exists, otherwise `./entry.png`.
The drawing is generated in code; if PIL or a bold font is unavailable,
the bundled `artwork.png` (the same drawing) is copied instead.
