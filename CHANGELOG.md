# Changelog

Each release of `exercises.json`, newest first: the ids added, retired and renamed, and the entries
whose `measure`, `per_side` or `implements` changed. A release is tagged `<generated>.<revision>`.
Notes for the next release go under "Unreleased"; `tools/release.py` adds the rest.

## 2026-12-29.1

- Added: `short-foot-hold` (Short Foot Hold).

## 2026-12-27.1

- `single-leg-pogo-jump` gains the aliases Single-Leg Hop and Single Leg Hops.
- Added: `single-leg-balance` (Single-Leg Balance), `single-leg-bent-knee-calf-raise` (Single-Leg Bent-Knee Calf Raise).
- Edited 7 other entries (how-to, muscles, aliases, alternatives or other fields).

## 2026-12-10.6

- A review of the 95 exercises added in 2026-12-10.4 and .5, and of the Garmin mapping.
- `high-pull` moves to `full-body`, `box-jump-over` to `legs`.
- `band-triceps-extension` is now named Triceps Pushdown (Band); the old name stays as an alias.
- Aliases that meant another exercise are gone, and six how-tos are corrected.
- `mappings/garmin.json`: five matches removed (582 left) and one moved to the barbell version.
- Renamed: `band-triceps-extension` from Triceps Extension (Band) to Triceps Pushdown (Band).
- Edited 30 other entries (how-to, muscles, aliases, alternatives or other fields).

## 2026-12-10.5

- Added: `band-standing-hip-abduction` (Standing Hip Abduction (Band)).
- Edited 1 other entry (how-to, muscles, aliases, alternatives or other fields).

## 2026-12-10.4

- `mappings/garmin.json`: Garmin's strength exercises, as FIT files number them, matched to the list's
  ids. 587 of Garmin's exercises map to 462 of ours. The key is `"<exercise_category>:<exercise_name>"`,
  the two numbers a recorded set holds. Exercises without an exact match are left out.
- 94 new exercises, found while matching: more band, single-arm, weighted and hanging versions, jumps,
  medicine ball, sandbag, sled and battle rope work, Tire Flip, Double Under and Ring Muscle-Up.
- New equipment: `tire` and `sledgehammer`.
- New groups: `single-arm-press`, `medicine-ball-throw` and `floor-to-shoulder`; and, split from full
  ones, `single-leg-calf-raise`, `glute-bridge`, `knee-tuck`, `box-jump`, `sled` and `battle-rope`.
- Added: `90-90-stretch` (90/90 Stretch), `american-kettlebell-swing` (American Swing (Kettlebell)), `back-extension-hold` (Back Extension Hold), `backward-sled-drag` (Backward Sled Drag), `band-assisted-chin-up` (Assisted Chin-Up (Band)), `band-fire-hydrant` (Fire Hydrant (Band)), `band-glute-bridge` (Glute Bridge (Band)), `band-good-morning` (Good Morning (Band)), `band-internal-rotation` (Internal Rotation (Band)), `band-leg-extension` (Leg Extension (Band)), `band-push-up` (Push-Up (Band)), `band-straight-arm-pulldown` (Straight-Arm Pulldown (Band)), `band-triceps-extension` (Triceps Extension (Band)), `band-triceps-kickback` (Triceps Kickback (Band)), `band-trunk-rotation` (Trunk Rotation (Band)), `band-upright-row` (Upright Row (Band)), `barbell-hang-power-clean` (Hang Power Clean (Barbell)), `barbell-heel-elevated-squat` (Heel-Elevated Squat (Barbell)), `barbell-jump-squat` (Jump Squat (Barbell)), `battle-rope-slam` (Battle Rope Slam), `box-jump-over` (Box Jump Over), `burpee-box-jump` (Burpee Box Jump), `cable-preacher-curl` (Preacher Curl (Cable)), `cable-side-bend` (Side Bend (Cable)), `cable-skull-crusher` (Skull Crusher (Cable)), `cable-standing-row` (Standing Row (Cable)), `cable-underhand-seated-row` (Underhand Seated Row (Cable)), `cross-body-mountain-climber` (Cross-Body Mountain Climber), `depth-jump` (Depth Jump), `donkey-calf-raise` (Donkey Calf Raise), `double-arm-battle-rope-wave` (Double-Arm Battle Rope Wave), `double-crunch` (Double Crunch), `double-under` (Double Under), `dumbbell-clean-and-press` (Clean and Press (Dumbbell)), `dumbbell-front-foot-elevated-split-squat` (Front-Foot-Elevated Split Squat (Dumbbell)), `dumbbell-hammer-curl-to-press` (Hammer Curl to Press (Dumbbell)), `dumbbell-incline-neutral-grip-bench-press` (Incline Neutral-Grip Bench Press (Dumbbell)), `dumbbell-jump-squat` (Jump Squat (Dumbbell)), `dumbbell-lean-away-lateral-raise` (Lean-Away Lateral Raise (Dumbbell)), `dumbbell-pullover-to-triceps-extension` (Pullover to Triceps Extension (Dumbbell)), `dumbbell-push-press` (Push Press (Dumbbell)), `dumbbell-stiff-leg-deadlift` (Stiff-Leg Deadlift (Dumbbell)), `ez-bar-pullover` (Pullover (EZ Bar)), `ez-bar-reverse-curl` (Reverse Curl (EZ Bar)), `forward-sled-drag` (Forward Sled Drag), `glute-bridge-march` (Glute Bridge March), `hand-release-push-up` (Hand-Release Push-Up), `hanging-knees-to-elbows` (Hanging Knees-to-Elbows), `hanging-l-sit` (Hanging L-Sit), `hanging-oblique-knee-raise` (Hanging Oblique Knee Raise), `incline-skull-crusher-ez-bar` (Incline Skull Crusher (EZ Bar)), `kettlebell-bench-press` (Bench Press (Kettlebell)), `lat-foam-roll` (Lat Foam Roll), `lying-spinal-twist` (Lying Spinal Twist), `machine-donkey-calf-raise` (Donkey Calf Raise (Machine)), `man-maker` (Man Maker (Dumbbell)), `mcgill-curl-up` (McGill Curl-Up), `medicine-ball-chest-pass` (Chest Pass (Medicine Ball)), `medicine-ball-clean` (Clean (Medicine Ball)), `medicine-ball-overhead-throw` (Overhead Throw (Medicine Ball)), `medicine-ball-rotational-throw` (Rotational Throw (Medicine Ball)), `overhead-carry` (Overhead Carry (DB/KB)), `push-jerk` (Push Jerk (Barbell)), `ring-muscle-up` (Ring Muscle-Up), `sandbag-bear-hug-squat` (Bear Hug Squat (Sandbag)), `sandbag-clean` (Clean (Sandbag)), `sandbag-front-carry` (Front Carry (Sandbag)), `sandbag-shouldering` (Shouldering (Sandbag)), `side-lying-hip-adduction` (Side-Lying Hip Adduction), `side-plank-leg-lift` (Side Plank Leg Lift), `single-arm-cable-chest-press` (Single-Arm Chest Press (Cable)), `single-arm-dumbbell-bench-press` (Single-Arm Bench Press (Dumbbell)), `single-arm-dumbbell-swing` (Single-Arm Swing (Dumbbell)), `single-arm-floor-press` (Single-Arm Floor Press (DB/KB)), `single-arm-push-press` (Single-Arm Push Press (DB/KB)), `sledgehammer-slam` (Sledgehammer Slam), `snatch-grip-deadlift` (Snatch-Grip Deadlift (Barbell)), `spiderman-push-up` (Spiderman Push-Up), `squat-jack` (Squat Jack), `suspension-leg-curl` (Leg Curl (Suspension Trainer)), `suspension-pike` (Pike (Suspension Trainer)), `swiss-ball-back-extension` (Swiss Ball Back Extension), `swiss-ball-pike` (Swiss Ball Pike), `swiss-ball-rollout` (Swiss Ball Rollout), `tire-flip` (Tire Flip), `tuck-up` (Tuck-Up), `v-sit` (V-Sit), `wall-walk` (Wall Walk), `weighted-dead-bug` (Dead Bug (DB/KB)), `weighted-hanging-knee-raise` (Weighted Hanging Knee Raise), `weighted-hanging-leg-raise` (Weighted Hanging Leg Raise), `weighted-pistol-squat` (Weighted Pistol Squat), `weighted-plank` (Weighted Plank), `weighted-woodchopper` (Woodchopper (DB/KB)).
- Edited 274 other entries (how-to, muscles, aliases, alternatives or other fields).

## 2026-12-10.3

- New category: `full-body`, for lifts where legs and upper body move the weight together, and for
  carries and sled pulls. 32 exercises move to it from `legs`, `shoulders`, `back` and `abs`. Their
  muscles are unchanged.
- Edited 32 other entries (how-to, muscles, aliases, alternatives or other fields).

## 2026-12-10.2

- Secondary muscles made consistent between similar exercises. Traps: the dumbbell, kettlebell and
  band deadlifts, as on the barbell ones. Forearms: the stiff-leg, kickstand, single-leg and sumo
  deadlifts that lacked them, and the exercises done hanging from a bar (pull-ups, chin-ups, hanging
  leg raises, toes-to-bar, muscle-up, front lever). Assisted pull-ups, rows and pulldowns are
  unchanged.
- Edited 32 other entries (how-to, muscles, aliases, alternatives or other fields).

## 2026-12-10.1

- Plate-loaded machines are their own exercises where both kinds are common: Plate-Loaded Seated Row,
  Chest Press and Shoulder Press (Machine). The same number is a different load on a plate-loaded
  machine and on one with a stack or a motor, so each keeps its own history. The iso-lateral and
  leverage names moved to them as aliases, and `mappings/hevy.json` now maps Hevy's Iso-Lateral Row,
  Iso-Lateral Low Row, Iso-Lateral Chest Press and Shoulder Press (Machine Plates) to them.
- Added: `plate-loaded-chest-press` (Plate-Loaded Chest Press (Machine)), `plate-loaded-seated-row` (Plate-Loaded Seated Row (Machine)), `plate-loaded-shoulder-press` (Plate-Loaded Shoulder Press (Machine)).
- Edited 8 other entries (how-to, muscles, aliases, alternatives or other fields).

## 2026-12-09.1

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
- Added: `air-bike` (Air Bike), `around-the-world` (Around the World (Dumbbell)), `assisted-pistol-squat` (Assisted Pistol Squat), `band-bent-over-row` (Bent-Over Row (Band)), `band-chest-fly` (Chest Fly (Band)), `band-chest-press` (Chest Press (Band)), `band-lat-pulldown` (Lat Pulldown (Band)), `band-squat` (Squat (Band)), `barbell-behind-the-back-wrist-curl` (Behind-the-Back Wrist Curl (Barbell)), `barbell-bulgarian-split-squat` (Bulgarian Split Squat (Barbell)), `barbell-deadlift-high-pull` (Sumo Deadlift High Pull (Barbell)), `barbell-drag-curl` (Drag Curl (Barbell)), `barbell-front-raise` (Front Raise (Barbell)), `barbell-jump-shrug` (Jump Shrug (Barbell)), `barbell-partial-glute-bridge` (Partial Glute Bridge (Barbell)), `barbell-preacher-curl` (Preacher Curl (Barbell)), `barbell-seal-row` (Seal Row (Barbell)), `barbell-single-leg-romanian-deadlift` (Single-Leg Romanian Deadlift (Barbell)), `barbell-single-leg-standing-calf-raise` (Single-Leg Standing Calf Raise (Barbell)), `barbell-spider-curl` (Spider Curl (Barbell)), `barbell-wide-grip-bench-press` (Wide-Grip Bench Press (Barbell)), `burpee-broad-jump` (Burpee Broad Jump), `burpee-over-the-bar` (Burpee Over the Bar), `cable-alternating-triceps-extension` (Alternating Triceps Extension (Cable)), `cable-bench-press` (Bench Press (Cable)), `cable-lateral-raise` (Lateral Raise (Cable)), `cable-shrug` (Shrug (Cable)), `cable-wide-grip-seated-row` (Wide-Grip Seated Row (Cable)), `downward-dog` (Downward Dog), `dumbbell-curtsy-lunge` (Curtsy Lunge (Dumbbell)), `dumbbell-incline-hammer-curl` (Incline Hammer Curl (Dumbbell)), `dumbbell-overhead-lunge` (Overhead Lunge (Dumbbell)), `dumbbell-preacher-curl` (Preacher Curl (Dumbbell)), `dumbbell-reverse-curl` (Reverse Curl (Dumbbell)), `dumbbell-reverse-grip-concentration-curl` (Reverse-Grip Concentration Curl (Dumbbell)), `dumbbell-seal-row` (Seal Row (Dumbbell)), `dumbbell-single-arm-triceps-kickback` (Single-Arm Triceps Kickback (Dumbbell)), `dumbbell-standing-shoulder-press` (Standing Shoulder Press (Dumbbell)), `dumbbell-waiter-curl` (Waiter Curl (Dumbbell)), `frog-jump` (Frog Jump), `front-lever-raise` (Front Lever Raise), `goblet-thruster` (Goblet Thruster (DB/KB)), `hollow-rock` (Hollow Rock), `kettlebell-around-the-world` (Around-the-Body Pass (Kettlebell)), `kettlebell-halo` (Halo (Kettlebell)), `kettlebell-two-hand-curl` (Two-Hand Bicep Curl (Kettlebell)), `kipping-pull-up` (Kipping Pull-Up), `landmine-single-arm-shoulder-press` (Single-Arm Shoulder Press (Landmine)), `lateral-box-jump` (Lateral Box Jump), `lateral-lunge` (Lateral Lunge), `lateral-squat` (Lateral Squat), `lying-elbow-to-knee` (Elbow-to-Knee Crunch), `lying-neck-extension` (Lying Neck Extension), `lying-neck-flexion` (Lying Neck Flexion), `machine-rotary-calf-raise` (Rotary Calf Raise (Machine)), `machine-seated-dip` (Seated Dip (Machine)), `machine-seated-leg-press` (Seated Leg Press (Machine)), `machine-shrug` (Shrug (Machine)), `machine-single-leg-standing-calf-raise` (Single-Leg Standing Calf Raise (Machine)), `machine-squat` (Squat (Machine)), `overhead-plate-raise` (Overhead Raise (Plate)), `plate-curl` (Bicep Curl (Plate)), `plate-neck-extension` (Neck Extension (Plate)), `plate-press` (Press-Out (Plate)), `plate-svend-press` (Svend Press (Plate)), `press-under` (Press Under (Barbell)), `ring-pull-up` (Ring Pull-Up), `ring-push-up` (Ring Push-Up), `sandbag-walking-lunge` (Walking Lunge (Sandbag)), `single-arm-cable-crossover` (Single-Arm Chest Fly (Cable)), `sled-pull` (Sled Pull), `smith-machine-bent-over-row` (Bent-Over Row (Smith Machine)), `smith-machine-deadlift` (Deadlift (Smith Machine)), `smith-machine-decline-bench-press` (Decline Bench Press (Smith Machine)), `smith-machine-hip-thrust` (Hip Thrust (Smith Machine)), `smith-machine-romanian-deadlift` (Romanian Deadlift (Smith Machine)), `spiderman` (Spiderman Plank), `sprint` (Sprint), `squat-row` (Squat Row (Cable)), `sternum-pull-up` (Sternum Pull-Up), `suspension-squat` (Squat (Suspension Trainer)), `suspension-trainer-front-raise` (Front Raise (Suspension Trainer)), `weighted-back-extension` (Weighted Back Extension), `weighted-chin-up` (Weighted Chin-Up), `weighted-decline-crunch` (Weighted Decline Crunch), `weighted-sissy-squat` (Weighted Sissy Squat), `weighted-sit-up` (Weighted Sit-Up).
- Renamed: `alternative-db-gorilla-rows` from Gorilla Row (Dumbbell) to Gorilla Row (DB/KB), `dumbbell-sumo-squat` from Sumo Squat (Dumbbell) to Sumo Squat (DB/KB).
- Edited 328 other entries (how-to, muscles, aliases, alternatives or other fields).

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
