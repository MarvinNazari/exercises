---
name: exercise-library
description: Add, change, retire, check or release exercises in this repo's exercise list (exercises.json). Covers finding new exercises in wger, triage (keep, merge, drop), writing entries with helper agents, checking every draft against the rules and wger's wording, reading every entry, the pull request, and the release. Use it whenever someone wants to add or fix an exercise, a muscle, measure or how-to, refresh from wger, check the list or release it, even if they don't say "exercise library".
---

# Exercise list

`exercises.json` is the source: edit it by hand or with `tools/`. Read `CONVENTIONS.md` before
writing or judging any entry, `references/writer-brief.md` before handing writing to helper agents,
and `references/review.md` before reading entries.

Never remove an entry, change an id or set `retired` back to false: workouts store ids, and readers
turn down a file that drops one.

## Steps

1. **Branch.** From an up-to-date main, branch `exercises/<yyyy-mm-dd>-<what>`.
2. **Find new.** `python3 tools/wger_new.py` pages wger serially, a second apart (never in a loop:
   wger is a free service). It prints each wger exercise not yet seen with a proposed id, what wger
   renamed since the last run, and what wger deleted (ours stay). A `!` line means a wger category,
   muscle or equipment id has no value of ours: map it in `wger_new.py`'s `WGER_` tables.
   `python3 tools/wger_new.py crossref` lists names two other public lists have and we don't: prompts
   to look, never a source. A request from a person (a missing exercise) skips this step.
   `python3 tools/garmin_new.py` lists the exercises Garmin added since `mappings/garmin.json` was last
   checked; add the exact matches to the mapping, then run it with `seen`. After new entries of ours,
   `garmin_new.py unmatched` shows which older ones may now have a match.
3. **Triage** each candidate before anyone writes: keep it, merge it into an existing entry (its name
   becomes an alias there), or drop it (CONVENTIONS.md, New, merged or dropped). Record a wger
   exercise you merge or drop with `python3 tools/wger_new.py skip <wger id> "merged into <id>"` or
   `"dropped: why"`; it is never offered again. An entry already in a release is never removed: a copy
   is retired with `python3 tools/alternatives.py retire <id>` (it also takes the id out of every
   live alternatives list) and its name goes to the kept entry's aliases.
4. **Write.** A handful you write yourself. For more, give each area (chest and shoulders, back, arms,
   legs, core and cardio) to a writer agent (Opus) with `references/writer-brief.md`, in parallel.
   Drafts are JSON lists of entries in the list's own shape, plus `wger` (the wger id of a new one)
   and optional `flag` and `suggest`. Writers never edit `exercises.json`.
5. **Check.** `python3 tools/check.py --draft <draft>` and, after `python3 tools/check.py
   descriptions` has cached wger's texts in `.build/`, `python3 tools/check.py --wger --draft
   <draft>`. Both must print `clean`. Send failures back to the writer to reword; stock phrases count.
6. **Read every entry** with `references/review.md`: is it the exercise the name says, with the right
   muscles, measure, per side, implements, level, group and pattern. The script can't judge that.
   Weigh each `flag` and `suggest`. For someone else to review, `python3 tools/page.py <draft> -o
   review.html` draws the draft as cards.
7. **Merge.** `python3 tools/merge.py <draft>` folds it in (new entries get ranked alternatives, the
   wger id is recorded). Then `python3 tools/alternatives.py diff`: entries whose stored list differs
   from the ranking now that the new ones exist. Take the sensible ones with `python3
   tools/alternatives.py propose --write <id>...` (it never touches entries not named); read the
   alternatives of every new or changed entry and of the common lifts. A list the rules get wrong is
   set by hand and named in `tools/data/common.json` → `hand_set`.
8. **Check and test.** `python3 tools/check.py` prints `clean`; `python3 -m unittest discover -s
   tools/tests` passes. Add notes for the changelog under "Unreleased" in `CHANGELOG.md` if a change
   needs words beyond the ids.
9. **Pull request.** Commit `exercises.json`, `tools/data/` and any tool change together and open a
   pull request. CI runs the check and the tests.
10. **Release** after the merge, on a clean, up-to-date main: `python3 tools/release.py --dry-run`,
    then `python3 tools/release.py`. It stamps `generated` and `revision`, writes `exercises.txt` and
    the changelog entry, commits "Release <date>.<revision>" and tags it. Then `git push origin main
    <tag>`; the Pages workflow publishes it. Check that https://wavio.co/exercises/exercises.json
    serves the new `generated` and `revision`.
11. **Report:** counts (new, merged, dropped, retired, changed measures), anything someone must
    decide, and the release tag.
