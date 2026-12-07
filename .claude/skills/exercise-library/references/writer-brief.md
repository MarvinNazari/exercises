# Writer brief

Give this, with paths filled in, to each writer agent (one per area). The lead checks and reads
everything a writer returns.

---

You are writing entries for an exercise list, area **<area>** (<n> exercises). Apps offer these
exercises in strength workouts, and the rules are agreed. Your entries are checked by a script and
read by the lead, so follow the rules exactly.

**Read first:** `CONVENTIONS.md` (the rules), then ten entries of `exercises.json` across different
categories to match their voice, length and choices. `README.md`, Fields, says what each field means.

**Your worklist:** `<scratch>/work/<area>.json`. Per exercise: the proposed `id` (never change it),
the `wger` id when it comes from wger, wger's name, aliases and facts as a starting point, and, for an
existing entry, what should change and why.

**Your output:** `<scratch>/work/<area>_out.json`, a JSON list, one object per worklist entry, in
worklist order, each in the list's own shape: `id`, `name`, `aliases`, `category`, `muscles`,
`secondary`, `equipment`, `variation_group` (an existing group id, a new one per the conventions, or
null), `measure`, `per_side`, `pattern`, `implements` (only when 2), `level`, `mechanic` (left out
for holds, stretches, mobility and cardio) and `how_to` (Markdown: `**Setup.** ...`, a blank line,
`**Movement.** ...`, a blank line, `**Keep steady.** ...`). Keep `wger` when the worklist gives it.
Optional: `flag` (something the lead should check) and `suggest` ("drop: why" or "merge into <id>:
why" for junk or a duplicate; still write it).

Don't write `alternatives`: they are ranked from the group and pattern you give.

Write only that file. Don't touch the repo, don't browse the web, don't download anything, and never
reuse or paraphrase wger's or anyone else's text.

**When done**, run `python3 tools/check.py --draft <scratch>/work/<area>_out.json` and, if
`.build/wger-descriptions.json` exists, the same with `--wger`, and fix every problem it prints for
your entries (reword in your own shape anything that shares wger's wording, stock phrases included).
Then report briefly: count written, every `flag` and `suggest` (id: text), and any rule you found
unclear.
