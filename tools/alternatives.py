#!/usr/bin/env python3
"""Ranks an exercise's alternatives from its group and pattern.

    python3 tools/alternatives.py propose <id>...          # print the ranked list beside the stored one
    python3 tools/alternatives.py propose --write <id>...  # store the ranked list in those entries
    python3 tools/alternatives.py diff                     # every live entry whose stored list differs
    python3 tools/alternatives.py retire <id>...           # retire entries, re-rank the lists that named them

Only the entries named are ever written. Entries chosen by hand
(tools/data/common.json, "hand_set") are listed by `diff` only with --all.

The ranking, best first: up to 5 from the exercise's own variation group,
then up to 3 from other groups of the same pattern that share a main muscle
(only for CROSS_PATTERNS, never from a specialty group). Within each: the
most used first (tools/data/common.json), then other equipment for a loaded
lift (the busy machine is the point) or no gear for a bodyweight move, then
the nearest level, then the plainest name. When the group has an easier
member, one always makes the list. Only exercises counted the same way
(reps, time or distance), and only live ones.
"""

import argparse
import sys

import library
import lists

# Patterns whose groups can stand in for one another (a dumbbell row for a cable row, a lat pulldown
# for a pull-up). The rest offer only their own group: one "shoulders" muscle can't tell a lateral raise
# from a rear delt fly, and a stretch or a skill has no stand-in outside its own kind.
CROSS_PATTERNS = {"vertical-pull", "horizontal-pull", "horizontal-push", "vertical-push", "squat", "lunge", "hinge",
                  "hip-extension", "elbow-flexion", "elbow-extension", "core-flexion", "core-rotation",
                  "core-stability", "calf", "cardio"}
# Groups too specialised to stand in for anything outside themselves.
SPECIALTY_GROUPS = {"advanced-pull-up", "advanced-push-up", "pull-up-hold", "squat-hold", "single-leg-squat", "l-sit"}
SAME_GROUP, SAME_PATTERN = 5, 3
# Equipment that is no gear to speak of: a move using only these is a bodyweight one.
NO_GEAR = {"bodyweight", "gym-mat", "pull-up-bar", "bench", "dip-station", "rings", "suspension-trainer", "plyo-box"}
LEVEL_RANK = {"beginner": 0, "intermediate": 1, "advanced": 2}


def alternatives_of(entry, pool, common):
    """An exercise's alternatives, best first (see the module's notes)."""
    group, pattern = entry.get("variation_group"), entry.get("pattern")
    counted = lists.COUNTED[entry["measure"]]
    level = LEVEL_RANK.get(entry.get("level"), 1)

    def needs_gear(exercise):
        return not set(exercise["equipment"]) <= NO_GEAR

    def order(other):
        if needs_gear(entry):
            gear = set(other["equipment"]) == set(entry["equipment"])
        else:
            gear = needs_gear(other)
        return (other["id"] not in common, gear, abs(LEVEL_RANK.get(other.get("level"), 1) - level),
                len(other["name"].split()), other["name"])

    candidates = [o for o in pool if o["id"] != entry["id"] and lists.COUNTED[o["measure"]] == counted]
    members = sorted((o for o in candidates if group and o.get("variation_group") == group), key=order)
    same = members[:SAME_GROUP]
    easier = [o for o in members if LEVEL_RANK.get(o.get("level"), 1) < level]
    if easier and not any(o in easier for o in same):
        # Too advanced is a reason to swap: an easier member always makes the list.
        same = same[:SAME_GROUP - 1] + easier[:1]
    cross = []
    if pattern in CROSS_PATTERNS:
        cross = sorted((o for o in candidates
                        if o.get("pattern") == pattern and o.get("variation_group") != group
                        and o.get("variation_group") not in SPECIALTY_GROUPS
                        and set(o["muscles"]) & set(entry["muscles"])), key=order)[:SAME_PATTERN]
    return [o["id"] for o in same + cross]


def ranked(lib, ids, common=None):
    """The ranked list for each id, against the live entries."""
    common = set(library.data("common.json")["common"]) if common is None else common
    pool = [e for e in lib["exercises"] if not e.get("retired")]
    entries = library.by_id(lib)
    return {i: alternatives_of(entries[i], pool, common) for i in ids}


def write(lib, proposals):
    """Stores each proposal in its entry; an empty one leaves the field out."""
    entries = library.by_id(lib)
    for i, found in proposals.items():
        entries[i].pop("alternatives", None)
        if found:
            entries[i]["alternatives"] = found


def retire(lib, ids):
    """Sets `retired` on ids and takes them out of every list that names them: a live entry's
    ranked list is ranked again; a hand-set or retired entry's list just loses them. Returns the
    ids whose lists changed."""
    entries = library.by_id(lib)
    for i in ids:
        entries[i]["retired"] = True
    hand = set(library.data("common.json")["hand_set"])
    naming = [e["id"] for e in lib["exercises"] if set(e.get("alternatives", [])) & set(ids)]
    keep = [i for i in naming if i in hand or entries[i].get("retired")]
    proposals = ranked(lib, [i for i in naming if i not in keep])
    proposals |= {i: [a for a in entries[i]["alternatives"] if a not in ids] for i in keep}
    write(lib, proposals)
    return naming


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("propose")
    p.add_argument("ids", nargs="+")
    p.add_argument("--write", action="store_true")
    r = sub.add_parser("retire")
    r.add_argument("ids", nargs="+")
    d = sub.add_parser("diff")
    d.add_argument("--all", action="store_true", help="include the hand-set entries")
    args = parser.parse_args(argv)
    lib = library.load()
    entries = library.by_id(lib)
    if args.command == "retire":
        unknown = [i for i in args.ids if i not in entries or entries[i].get("retired")]
        if unknown:
            sys.exit(f"not live entries of the list: {unknown}")
        naming = retire(lib, args.ids)
        library.save(lib)
        print(f"retired {', '.join(args.ids)}; lists changed: {', '.join(naming) or 'none'}")
        print("Put the retired names into the kept entry's aliases where it merges into one.")
        return 0
    if args.command == "diff":
        hand = set(library.data("common.json")["hand_set"])
        live = [e["id"] for e in lib["exercises"] if not e.get("retired") and (args.all or e["id"] not in hand)]
        differ = {i: found for i, found in ranked(lib, live).items() if found != entries[i].get("alternatives", [])}
        for i, found in differ.items():
            print(f"{i}\n  stored: {entries[i].get('alternatives', [])}\n  ranked: {found}")
        print(f"{len(differ)} of {len(live)} differ")
        return 0
    unknown = [i for i in args.ids if i not in entries]
    if unknown:
        sys.exit(f"not in the list: {unknown}")
    retired = [i for i in args.ids if entries[i].get("retired")]
    if retired:
        sys.exit(f"retired, their lists stay as they are: {retired}")
    proposals = ranked(lib, args.ids)
    for i, found in proposals.items():
        same = found == entries[i].get("alternatives", [])
        print(f"{i} ({entries[i]['name']}){' unchanged' if same else ''}")
        for n, other in enumerate(found, 1):
            print(f"  {n}. {other} ({entries[other]['name']})")
        if not same:
            print(f"  stored: {entries[i].get('alternatives', [])}")
    if args.write:
        write(lib, proposals)
        library.save(lib)
        print(f"wrote {len(proposals)} entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
