# Changelog

Each release of `exercises.json`, newest first: the ids added, retired and renamed, and the entries
whose `measure`, `per_side` or `implements` changed. A release is tagged `<generated>.<revision>`.
Notes for the next release go under "Unreleased"; `tools/release.py` adds the rest.

## Unreleased

- `mappings/hevy.json`: Hevy's exercise ids matched to the list's ids, started from the map
  Jae ([@agiantwhale](https://github.com/agiantwhale)) made for
  [workoutcontext](https://github.com/agiantwhale/workoutcontext), with thanks. Checked against the list by `tools/mappings.py` and before every release.
- 87 new exercises, so every strength exercise in Hevy's built-in list has an id: the ones the list
  lacked, plus one-weight versions of the curl and thruster and the single-arm dumbbell kickback.
  Six more Hevy exercises are names (aliases) of entries already here, and Hevy's names are
  aliases where they differ from ours.
- New equipment and bracket: `sandbag` (Sandbag).
- New groups, split from full ones: `machine-squat`, `walking-lunge`, `horizontal-jump` and
  `single-arm-pulldown`.

## 2026-12-07.2

- Five dumbbell entries also take a kettlebell and are named `(DB/KB)`: Bear Crawl Pull-Through,
  Russian Twist, Overhead Triceps Extension, Kroc Row and Suitcase Carry. Ids, measures and
  implements are unchanged.
- The woodchoppers and lifts move from the `rotation` group to their own, `woodchop`.
- Added: `cable-bear-crawl-pull-through` (Bear Crawl Pull-Through (Cable)), `cable-lying-leg-curl` (Lying Leg Curl (Cable)), `cable-standing-hip-abduction` (Standing Hip Abduction (Cable)), `cable-standing-leg-curl` (Standing Leg Curl (Cable)), `half-kneeling-cable-reverse-woodchopper` (Half-Kneeling Reverse Woodchopper (Cable)), `half-kneeling-cable-woodchopper` (Half-Kneeling Woodchopper (Cable)), `half-kneeling-woodchopper` (Half-Kneeling Woodchopper (DB/KB)), `reverse-plank-knee-raise` (Reverse Plank Knee Raise), `single-leg-pogo-jump` (Single-Leg Pogo Jump), `weighted-bench-dip` (Weighted Bench Dip), `weighted-decline-push-up` (Weighted Decline Push-Up), `weighted-step-down` (Step-Down (DB/KB)).
- Renamed: `bear-crawl-pull-through` from Bear Crawl Pull-Through (Dumbbell) to Bear Crawl Pull-Through (DB/KB), `dumbbell-triceps-extension` from Overhead Triceps Extension (Dumbbell) to Overhead Triceps Extension (DB/KB), `kettlebell-high-knee-march` from High Knee March (Kettlebell) to Standing Hip Flexion (Kettlebell), `kroc-row` from Kroc Row (Dumbbell) to Kroc Row (DB/KB), `russian-twist` from Russian Twist (Dumbbell) to Russian Twist (DB/KB), `suitcase-carry` from Suitcase Carry (Dumbbell) to Suitcase Carry (DB/KB).
- Edited 34 other entries (how-to, muscles, aliases, alternatives or other fields).

## 2026-12-07.1

- The list moves from the Cadence app's repository to its own, served at
  https://wavio.co/exercises/. The entries are as in the release of 2026-11-26 (revision 4): 770
  exercises, 9 of them retired.
- The licence line's link now points to https://wavio.co/exercises/.
