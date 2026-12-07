# Exercise list

A public list of exercises, `exercises.json`, maintained by Wavio and served by GitHub Pages at
https://wavio.co/exercises/ (this repo is a project site of the user site that has the custom domain
wavio.co). Cadence reads it; other apps may. `README.md` is the public spec and the Pages front page;
`CONVENTIONS.md` is how every entry is written.

## Promises (README.md, Promises)

- An id never changes and is never given to another exercise.
- A release never removes an id: a gone exercise stays with `retired: true`, and `retired` only goes
  from false to true.
- A newer release has a later `generated`, or the same day and a higher `revision`.
- `format` is 1: fields may be added. An incompatible change is a new `format` value and a new
  `oneOf` branch in `exercises.schema.json` (no version in the file name); readers check `format`.
- Each entry carries its own `measure`, `per_side` and `implements`; with 2 implements a set's weight
  is one implement's.

## Where things are

- `exercises.json`: THE source, edited by hand or by the tools. One exercise per line, sorted by id,
  fields in `tools/lists.py` → `ORDER` (`tools/merge.py --format` restores the layout).
- `exercises.txt`, `CHANGELOG.md` entries, `generated` and `revision`: written by `tools/release.py`
  only.
- `exercises.schema.json`: written by `tools/schema.py` from `tools/lists.py`.
- `tools/`: `check.py`, `alternatives.py`, `merge.py`, `wger_new.py`, `release.py`, `page.py`,
  `schema.py`, `lists.py` (allowed values), `library.py` (file layout, tags); tests in `tools/tests/`.
- `tools/data/`: `wger-ids.json` (wger id → our id, groups, removed, renamed), `removed.json`
  (taken out before the first release, never handed out again), `common.json` (most used exercises,
  hand-set alternatives), `frames.json` (illustrations, unused while no pictures ship).
- `.claude/skills/exercise-library/`: how to add or change exercises.

## Rules

- Never remove an entry, never change an id, never set `retired` back to false.
- wger's texts are fetched only to check drafts against (`tools/check.py descriptions`), cached in
  `.build/`, never committed. How-tos are written from nothing.
- wger is a free service: fetch serially, a second apart, never in a loop.
- Run `python3 tools/check.py` and `python3 -m unittest discover -s tools/tests` before committing.
- Releases: `tools/release.py` on a clean main after the change is merged; it commits and tags but
  never pushes. Push main and the tag together.
- Plain, factual docs: no marketing words, no em dashes, sentence case headings.
