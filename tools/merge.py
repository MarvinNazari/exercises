#!/usr/bin/env python3
"""Merges a checked draft into exercises.json.

    python3 tools/merge.py <draft.json>   # check the draft as if merged, then write it in
    python3 tools/merge.py --format       # rewrite exercises.json in its one layout

A draft is a JSON list of entries in the list's own shape (README.md, the
fields), plus optionally:

- `wger`: the wger exercise id a new entry comes from, recorded in
  tools/data/wger-ids.json so tools/wger_new.py stops offering it;
- `flag` and `suggest`: notes for the reviewer, dropped on merge.

An entry replaces the one with its id, keeping `retired` when the old one had
it. A new entry with no `alternatives` gets the ranked list
(tools/alternatives.py); an existing one keeps its stored list. Nothing is
merged while the check finds a problem in the draft's entries. Ids taken out
before the first release, or renamed then, are never handed out again.
"""

import json
import sys

import alternatives
import check
import library

NOTES = ("flag", "suggest", "wger")


def wger_ids_text(table):
    """tools/data/wger-ids.json in its layout: about, then one row per line in each map."""
    def rows(mapping, key):
        return [f'  {json.dumps(str(k))}: {json.dumps(mapping[k])}' for k in sorted(mapping, key=key)]
    wger = rows(table["wger"], lambda k: int(k))
    groups = rows(table["groups"], lambda k: table["groups"][k])
    removed = rows(table["removed"], lambda k: int(k))
    renamed = rows(table["renamed"], lambda k: k)

    def block(name, lines, last=False):
        body = ',\n'.join(lines) + ('\n' if lines else '')
        return f' "{name}": {{\n' + body + ' }' + ('\n' if last else ',\n')
    return ('{\n "about": ' + json.dumps(table["about"]) + ',\n' + block("wger", wger) + block("groups", groups)
            + block("removed", removed) + block("renamed", renamed, last=True) + '}\n')


def merge(lib, draft, table):
    """Folds the draft into lib and the wger table, in place; returns (new ids, replaced ids)."""
    entries = library.by_id(lib)
    taken_wger = {**table["wger"], **table["removed"]}
    new, replaced = [], []
    for raw in draft:
        entry = {k: v for k, v in raw.items() if k not in NOTES}
        i = entry["id"]
        if raw.get("wger") is not None:
            key = str(raw["wger"])
            if key in taken_wger and taken_wger[key] != i:
                sys.exit(f"{i}: wger {key} is already {taken_wger[key]}")
            table["wger"][key] = i
        if i in entries:
            if entries[i].get("retired"):
                entry["retired"] = True
            if "alternatives" not in entry and "alternatives" in entries[i]:
                entry["alternatives"] = entries[i]["alternatives"]
            replaced.append(i)
        else:
            new.append(i)
        entries[i] = entry
    lib["exercises"] = sorted(entries.values(), key=lambda e: e["id"])
    to_rank = [i for i in new if "alternatives" not in entries[i]]
    alternatives.write(lib, alternatives.ranked(lib, to_rank))
    return new, replaced


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--format"]:
        library.save(library.load())
        print("exercises.json rewritten in its layout")
        return 0
    if len(argv) != 1:
        sys.exit(__doc__)
    draft = library.load(argv[0])
    lib = library.load()
    table = library.data("wger-ids.json")
    removed = library.data("removed.json")["removed"]
    banned = [e["id"] for e in draft if e["id"] in removed or e["id"] in table["renamed"]]
    if banned:
        sys.exit(f"ids taken out or renamed before the first release, never given again: {banned}")
    found = check.run(check.with_draft(lib, draft), only={e["id"] for e in draft})
    found = [p for p in found if not p.startswith(("generated", "revision", "header"))]
    if found:
        sys.exit("fix these first (tools/check.py --draft):\n" + "\n".join(found))
    new, replaced = merge(lib, draft, table)
    library.save(lib)
    (library.DATA / "wger-ids.json").write_text(wger_ids_text(table), encoding="utf-8")
    print(f"{len(new)} new, {len(replaced)} replaced. New entries' alternatives are ranked; "
          "run tools/alternatives.py diff for others the change moves, then tools/check.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
