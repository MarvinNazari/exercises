# Exercise list

The exercise list behind [Cadence](https://wavio.co/cadence), an iPhone app for your
[intervals.icu](https://intervals.icu) training
([Download on the App Store](https://apps.apple.com/app/id6811872692)).

Strength, mobility and conditioning exercises in one JSON file, each with a stable id, a name, its
muscles, equipment, how a set is measured, a short how-to and the exercises that can stand in for it.
It is maintained by Wavio and free to use under CC BY-SA 4.0.

- [exercises.json](https://wavio.co/exercises/exercises.json): the list.
- [exercises.txt](https://wavio.co/exercises/exercises.txt): one exercise per line (id, name,
  category, measure, and `per_side` or `implements=2`), small enough for a language model's prompt.
  Endurance sessions and retired exercises are left out.
- [exercises.schema.json](https://wavio.co/exercises/exercises.schema.json): the JSON Schema, one
  for every format.
- [mappings/hevy.json](https://wavio.co/exercises/mappings/hevy.json): Hevy's exercise ids matched to
  these ids (see [Mappings](#mappings)).
- [mappings/garmin.json](https://wavio.co/exercises/mappings/garmin.json): the exercise numbers in Garmin's
  FIT files matched to these ids.
- [CHANGELOG.md](CHANGELOG.md): what each release added, retired, renamed or changed.
- [CONVENTIONS.md](CONVENTIONS.md): the rules every entry follows.

Strength workouts that name exercises by these ids are described at
[wavio.co/cadence/strength-format](https://wavio.co/cadence/strength-format/).

## Promises

- An id never changes and is never given to another exercise.
- A release never removes an id. An exercise that goes stays in the file with `retired: true`.
- A newer release has a later `generated` date, or the same date and a higher `revision`.
- `format` is 1. Fields and new values may be added within a format; readers ignore what they don't
  know. An incompatible change gets a new `format` value and its own branch in the same schema, so
  readers check `format` before reading the rest.
- Each entry carries its own `measure`, `per_side` and `implements`. Copy them into a workout, so the
  workout reads the same without the list.
- With `implements: 2`, a set's `kg` is one implement's weight: two 20 kg dumbbells are 20.

## The file

```json
{
 "format": 1,
 "generated": "2026-12-08",
 "revision": 1,
 "licence": "Exercise library by Wavio (https://wavio.co/exercises/), CC BY-SA 4.0 ...",
 "exercises": [
  {"id":"benchpress-dumbbells","name":"Bench Press (Dumbbell)","aliases":["Dumbbell Bench Press"], ...},
  ...
 ]
}
```

| Header | |
| --- | --- |
| `format` | 1. Decides how the rest of the file reads; check it first. |
| `generated` | The release's date (UTC), `YYYY-MM-DD`. |
| `revision` | 1 for a day's first release, then 2, 3 and so on. |
| `licence` | The licence and credits, in one line. |
| `exercises` | Every exercise, sorted by id, retired ones included. One per line. |

## Fields

The [schema](exercises.schema.json) says the same for programs. It covers every format: its root has
one branch per `format` value, today only format 1, and a later format is added as a branch beside
it. A field marked optional is left
out rather than written as `null` or `false`.

| Field | Type | |
| --- | --- | --- |
| `id` | string | Kebab-case. Never changes, never reused. Some ids read differently from today's name, so look ids up here rather than making them from a name. |
| `name` | string | `Movement (Equipment)` in Title Case, such as `Bench Press (Barbell)`. May change between releases. |
| `aliases` | strings | Other names: older names, merged copies' names, common names and abbreviations. May be empty. |
| `category` | one of 9 | Body area, see below. |
| `muscles` | muscles | The one to three muscles the exercise is for. |
| `secondary` | muscles | Other muscles that work hard. May be empty. |
| `equipment` | equipment | Every piece used; `bodyweight` when nothing else. |
| `variation_group` | string or null | Exercises that can stand in for one another share a group id, such as `flat-press`. `null` for none. |
| `measure` | one of 8 | What a set records, see below. |
| `per_side` | boolean | `true` when each side counts its own reps, time or distance: 8 reps is 8 a side. |
| `pattern` | one of 38 | The movement pattern, see below. |
| `implements` | `2` | Optional. Two dumbbells, kettlebells or cable stacks used at once. A set's weight is then one of them. |
| `level` | one of 3 | `beginner`, `intermediate` or `advanced`: how much practice it needs (CONVENTIONS.md, Level). |
| `mechanic` | one of 2 | Optional. `compound` when two or more joints move, `isolation` when one does. Left out for holds, stretches, mobility drills and cardio. |
| `retired` | `true` | Optional. No longer offered (merged into another, usually), kept so saved workouts still find it. Don't offer it for new workouts. |
| `alternatives` | ids | Optional. Up to 8 live exercises that can stand in for this one, best first. |
| `how_to` | string | Markdown in three paragraphs: `**Setup.**`, `**Movement.**` and `**Keep steady.**` |

**Categories:** `arms`, `legs`, `abs`, `chest`, `back`, `shoulders`, `calves`, `full-body` (lifts
where legs and upper body move the weight together, and loaded carries), `cardio` (circuit moves and
cardio machines), `endurance` (whole runs, rides, walks and swims; a strength picker leaves
them out).

**Measures:**

| Measure | A set has | For example |
| --- | --- | --- |
| `weight_reps` | weight, reps | Barbell squat |
| `assisted_reps` | weight taken off the body, reps | Assisted pull-up |
| `weighted_reps` | weight added to the body, reps | Weighted pull-up |
| `reps` | reps | Push-up |
| `time` | seconds | Plank |
| `weight_time` | weight, seconds | Weighted hold |
| `distance_time` | metres, seconds | Row |
| `weight_distance` | weight, metres | Farmer's carry |

**Muscles:** `biceps`, `triceps`, `forearms`, `shoulders`, `chest`, `lats`, `traps`, `lower-back`,
`abs`, `obliques`, `glutes`, `quads`, `hamstrings`, `adductors`, `abductors`, `hip-flexors`, `calves`,
`neck`, `brachialis`, `serratus`, `soleus`, `tibialis`.

**Equipment:** `barbell`, `dumbbell`, `kettlebell`, `cable`, `machine`, `smith-machine`, `trap-bar`,
`ez-bar`, `bench`, `incline-bench`, `pull-up-bar`, `resistance-band`, `swiss-ball`, `gym-mat`, `plate`,
`landmine`, `suspension-trainer`, `bodyweight`, `medicine-ball`, `plyo-box`, `ab-wheel`, `jump-rope`,
`battle-rope`, `sled`, `foam-roller`, `dip-station`, `roman-chair`, `rings`, `hangboard`, `sandbag`,
`tire`, `sledgehammer`.

**Patterns:** `vertical-pull`, `horizontal-pull`, `horizontal-push`, `vertical-push`, `dip`, `squat`,
`lunge`, `hinge`, `chest-fly`, `shoulder-raise`, `shoulder-extension`, `rotator-cuff`, `scapular`,
`elbow-flexion`, `elbow-extension`, `wrist`, `grip`, `knee-extension`, `knee-flexion`,
`hip-abduction`, `hip-adduction`, `hip-extension`, `calf`, `tibialis`, `core-flexion`,
`core-rotation`, `core-stability`, `carry`, `olympic`, `jump`, `conditioning`, `cardio`, `endurance`,
`skill`, `stretch`, `mobility`, `neck`, `deep-core`.

New values may be added to these lists in a release. A reader that meets one it doesn't know can
show the entry without it.

## Using it

- Fetch `https://wavio.co/exercises/exercises.json`. Releases are occasional, so
  asking once a day is plenty.
- Ask conditionally: send back the `ETag` as `If-None-Match` and the `Last-Modified` as
  `If-Modified-Since`, and a 304 means the copy you have is current.
- Use a plain `User-Agent` that names your app, and nothing about the person using it.
- Before you replace a copy you have, check that the new one has a `format` you read, has every id
  your copy has, and is newer: a later `generated`, or the same date and a higher `revision`. Keep
  your copy otherwise.
- Ship a copy with your app, so it works offline and on the first launch.
- Look exercises up by `id`. Show retired ones when a saved workout names them; offer only live ones
  for new workouts.

## Mappings

`mappings/` holds one file per app, matching the app's own exercise ids to ids in this list, for
importing that app's workouts:

- `mappings/hevy.json`: Hevy's built-in exercise templates, by their `exercise_template_id`.
- `mappings/garmin.json`: Garmin's exercises, by the two numbers a FIT file's set holds,
  `"<exercise_category>:<exercise_name>"`. Category 0 and exercise 1 are `"0:1"`, the bench press. A
  set's category and exercise are lists, the watch's guesses in order; look up the first. One that
  isn't in the file gets its name from the FIT profile, in Garmin's
  [SDK](https://github.com/garmin/fit-javascript-sdk/blob/main/src/profile.js).

```json
{"format": 1, "source": "...", "licence": "...", "exercises": {
  "79D0BB3A": {"id": "bench-press"},
  "3601968B": {"id": "benchpress-dumbbells"}
}}
```

- An exercise is in the file only when it is the same exercise as the entry: same movement, same
  equipment, same variant, the same number of dumbbells or kettlebells. One that isn't there has no
  such entry; show it by the app's own name.
- Take the name, `measure`, `per_side` and `implements` from the list's entry. Hevy logs the combined
  weight of a set (both dumbbells), so divide it by `implements`.
- Garmin's exercises seldom name a machine or the number of dumbbells. They are matched to the version
  its name describes, and left out where it could be several.
- `tools/garmin_new.py` reads Garmin's own table and lists what it added since the mapping was checked.
- The files change with the list and are checked against it before every release.

Thanks to Jae ([@agiantwhale](https://github.com/agiantwhale)) for the first version of the Hevy map,
made for [workoutcontext](https://github.com/agiantwhale/workoutcontext).

## Contributing

Open an issue for a missing exercise, a wrong muscle or measure, or a how-to that reads wrong. Pull
requests are welcome:

- Follow [CONVENTIONS.md](CONVENTIONS.md). Write how-tos in your own words; never copy or paraphrase
  another source.
- Never remove an entry or change an id. Retire an entry instead (`retired: true`).
- Run `python3 tools/check.py` and `python3 -m unittest discover -s tools/tests` (Python 3.9 or
  later). CI runs both.
- Releases are made from main with `tools/release.py`; a pull request leaves `generated`,
  `revision`, `exercises.txt` and the changelog's released entries alone, and may add notes under
  "Unreleased" in CHANGELOG.md.

`tools/` holds the scripts: `check.py` (every rule), `mappings.py` (checks `mappings/`), `alternatives.py` (ranks alternatives),
`merge.py` (folds a draft in), `wger_new.py` (finds new exercises in wger), `release.py`, `page.py`
(a review page for a draft) and `schema.py`. `tools/data/` holds the wger id table, the exercises
taken out before the first release, the most used exercises, and an illustrations table that is
unused while the list ships no pictures.

## Licence and credit

The list (`exercises.json`, `exercises.txt`, the schema and the documents) is © Wavio, licensed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). It is built on the exercise data of
[wger](https://wger.de) (CC BY-SA 4.0): the starting list of exercises and many names and aliases come
from it. The how-tos are written for this list. Credit both when you use it, for example: "Exercise
list by Wavio (wavio.co/exercises), built on wger (wger.de), CC BY-SA 4.0". `mappings/` is part of the list; the Hevy map's first version
was made by Jae ([@agiantwhale](https://github.com/agiantwhale)) for
[workoutcontext](https://github.com/agiantwhale/workoutcontext). The scripts in `tools/`
are MIT. See [LICENSE](LICENSE).
