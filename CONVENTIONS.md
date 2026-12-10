# Conventions

Every entry in `exercises.json` follows these rules, agreed on 12 Nov 2026. They are what makes 770
entries read as one list. `tools/check.py` enforces what a script can; a reviewer reads for the rest.

## Id

- Kebab-case, made once from the exercise's first name (`tools/wger_new.py` proposes one for an
  exercise new in wger). Workouts store ids, so an id is never changed or given to another exercise.
- Some ids read differently from today's name (`benchpress-dumbbells`, `pull-ups`): the name is what
  people see, so a bad id stays. 23 ids were changed once, before the first release; the old ones are
  in `tools/data/wger-ids.json` → `renamed` and are never handed out again.

## Name

- `Movement (Equipment)`, Title Case, singular: Bench Press (Barbell), Lateral Raise (Dumbbell),
  Lat Pulldown (Cable), Leg Press (Machine).
- The bracket names what carries the load, always, from: Barbell, Dumbbell, Kettlebell, Cable,
  Machine, Smith Machine, Trap Bar, EZ Bar, Band, Landmine, Plate, Suspension Trainer, Medicine Ball,
  Rings, Sandbag. Bench, mat, box, bar and ball are never in brackets.
- One exercise done the same with a dumbbell or a kettlebell (the weight only sits in the hand,
  on the chest or on a knee) is one entry, bracket `(DB/KB)`, both in its equipment and both old
  names as aliases: Goblet Squat, Single-Leg Deadlift, calf raises. Keep two where the implement
  changes the lift: a swing or snatch, a tibialis raise hung from the foot, a deadlift with two
  dumbbells at the sides against one kettlebell between the feet.
- Bodyweight gets no bracket: Pull-Up, Plank, Push-Up. Nor do endurance sessions: Run, Freestyle Swim.
- Variant words go in front, at most two: Incline Bench Press (Dumbbell), Single-Arm Row (Cable),
  Weighted Pull-Up, Assisted Pull-Up (Machine).
- One spelling: Pull-Up, Chin-Up, Push-Up, Sit-Up, Step-Up, Pulldown, Pushdown, Deadlift, Single-Arm,
  Single-Leg, Close-Grip, Wide-Grip.
- No left/right (per side is a field), no brand names (name the movement), English only.
- An id never changes, so renaming is always safe.

## Aliases

- wger's name when it differs from ours, every merged copy's name, other common names and
  abbreviations (RDL, OHP, Hex Bar Deadlift, Back Squat).
- Never one that differs from the name only in case or plural, never one that is another exercise's
  name, never one two exercises share.

## How-to

Three parts, Markdown, each one or two short sentences, about 50 to 90 words in all:

```
**Setup.** Where you stand or sit, the grip, the start position.

**Movement.** The rep, once.

**Keep steady.** What does not move.
```

- "You" form, plain words: shoulder blades, not scapulae.
- What the body does, nothing else: no sets, reps, loads, tempo ("slowly", "controlled"), breathing
  (except swim drills, where it is the drill), cues ("squeeze", "engage"), benefits, safety or
  medical claims, "should", "make sure".
- Per side: the movement ends "Do every rep on one side, then switch." Alternating: "Alternate sides;
  each side counts its own reps." Holds: "Hold … for the set time." Carries: "for the set distance".
- Written from nothing. Never reuse or paraphrase wger's text or any other source, even stock phrases:
  no run of seven words in common with wger's description of the same exercise
  (`tools/check.py --wger`).
- The standard version of the exercise, not a variation of it.

## Level

- **Beginner:** a new lifter does it well from the how-to alone. Machines, cables, most dumbbell and
  bodyweight basics, stretches. Leg Press, Goblet Squat, Push-Up, Plank.
- **Intermediate:** needs practice or a strength base: free-barbell compound lifts, balance or
  single-leg work, lifting your own bodyweight. Squat, Bench Press, Bulgarian Split Squat, Pull-Up.
- **Advanced:** needs coaching or months of base: Olympic lifts, gymnastic skills (levers, planches,
  muscle-ups), extreme range (pistol squat, Nordic curl).

Reference lists disagree often; this rule decides.

## Mechanic

- **Compound:** two or more joints move. **Isolation:** one joint moves, the rest hold still.
- Hip hinges, bridges and carries are compound (as every reference list has them).
- Holds, stretches, mobility drills and cardio get none (the field is left out).

## Muscles, category, equipment

- Primary: the 1 to 3 the exercise is for. Secondary: others that work hard, not every stabiliser.
  Stretches list what they stretch. From `MUSCLES` in `tools/lists.py`.
- Forearms are secondary where grip holds the whole load: deadlifts, shrugs and hanging from a bar with
  full bodyweight. Not on rows, pulldowns or assisted pull-ups. Traps are secondary on every deadlift
  from the floor with both legs.
- Category follows the primary muscles (traps → back, glutes and hamstrings → legs).
  `full-body` is a lift where legs and upper body move the weight together (cleans, snatches, jerks,
  thrusters, high pulls, get-ups), and carries and sled pulls hand over hand. Deadlifts, swings and
  overhead squats stay legs: the arms only hold (the American swing, lifted overhead, is full-body).
  A push press stays shoulders. `cardio` is circuit moves, sled pushes and drags, and cardio
  machines; `endurance` is whole runs, rides, walks, swims and swim drills, which a strength picker
  leaves out.
- Equipment is every piece used, never empty (bodyweight when nothing else); machines say machine,
  cable stations cable. From `EQUIPMENT` in `tools/lists.py`.

## Measure, per side, implements

- Measure from: weight_reps, assisted_reps, weighted_reps, reps, time, weight_time, distance_time,
  weight_distance. Holds and stretches time (weight_time holding a weight), carries weight_distance,
  assisted machines and bands assisted_reps, a weighted bodyweight move weighted_reps, cardio machines
  distance_time, timed conditioning time.
- Per side: each side counts its own reps, one side then the other or alternating (single-arm,
  single-leg, split squats, lunges, side planks, one-sided stretches, alternating curls).
- Implements: 2 when two dumbbells or kettlebells are held at once, or two cable stacks pulled (cable
  fly, crossover). The weight is always one implement's ("2 × 20 kg").
- A workout carries its own measure, so a corrected measure only changes workouts written after it.

## Alternatives

Each exercise has an `alternatives` list: up to 8 exercises, best first, that can stand in for it in a
session, for an app to offer when swapping an exercise. `tools/alternatives.py` ranks it from the group
and pattern below; where the rules get it wrong (the pull-up's assisted machine and band) the list is
set by hand, and the entry is named in `tools/data/common.json` → `hand_set`. The ranking: up to 5 from
the group, then up to 3 from other groups of the same pattern that share a main muscle (only for the
patterns in `CROSS_PATTERNS`, never from a specialty group); the most used exercises first
(`tools/data/common.json` → `common`), then other equipment for a loaded lift or no gear for a
bodyweight move, then the nearest level, then the plainest name; an easier group member always makes
the list; a hold never stands in for reps.

### Pattern

Every exercise has one movement `pattern` from `PATTERNS` in `tools/lists.py`: the pulls, pushes,
squat, lunge, hinge and hip extension; the isolation joints (elbow flexion, knee extension...); core
flexion, rotation, stability and deep core; carry, olympic, jump, conditioning, cardio, endurance;
skill, stretch, mobility, neck. Cross places only come from the main patterns: one "shoulders" muscle
can't tell a lateral raise from a rear delt fly, and a stretch or a skill has no stand-in outside its
kind.

### Group (`variation_group`)

A group is the exercises that can stand in for one another in a session: when the machine is busy,
the lift is too advanced, or the equipment isn't there, do this instead. Alternatives work the same
main muscles with the same kind of movement, in any equipment, angle or level. Similar is not
"as good": they can be easier or harder.

- Group by what substitutes in practice: presses by angle (flat, incline, decline) across barbell,
  dumbbell, Smith and machine; a lateral raise and a front raise are different groups.
- Easier stand-ins belong with the hard one: assisted and negative pull-ups sit with the pull-up.
- Usually 4 to 12 members, never 1 and never more than 12; split a big group by a real difference in
  movement (bent-over, single-arm and seated rows), not by equipment alone.
- Plain ids named after the movement: `lateral-raise`, `lat-pulldown`, `flat-press`.
- Stretches, mobility drills and foam rolling group by what they work (`hamstring-stretch`).
- An exercise with no real stand-in has none (`null`): the Turkish get-up.

## New, merged or dropped

- Keep a real variant (incline, close-grip, single-arm, a different implement) as its own exercise.
- A plate-loaded machine and a machine with a weight stack or a motor are two exercises, `Plate-Loaded
  … (Machine)` and `… (Machine)`: the same number is a different load on each. Brands of one kind merge.
- Merge: the same movement with the same equipment under another name, left/right twins, brand
  machines, non-English copies, tempo or pause variants of a lift that has no separate use. The
  copy's name becomes an alias of the kept exercise.
- Drop: not an exercise (breathing, rest, meditation), a routine of other exercises, a branded class,
  a fitness test, an entry with no describable movement.
- Triage happens before an exercise enters the list: a wger exercise merged or dropped is recorded
  with `tools/wger_new.py skip`. Once an entry is in a release it is never removed: when it turns out
  to be a copy, it gets `retired: true` and its name becomes an alias of the one it merges into.
