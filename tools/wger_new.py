#!/usr/bin/env python3
"""Finds exercises in wger that the list has not seen, for triage.

    python3 tools/wger_new.py                       # fetch wger, print what is new, gone or renamed there
    python3 tools/wger_new.py skip <wger id> "why"  # triaged away (merged or dropped): never offered again
    python3 tools/wger_new.py crossref              # names two other public lists have and we don't

wger (https://wger.de) is paged serially, 100 at a time, a second apart: it
is a free service, so never run this in a loop. The fetch is cached in
.build/ (never committed) and compared with the previous run's cache, so a
second run shows what wger renamed since. Only names and facts are used:
wger's descriptions are never copied into the list.

Each new exercise is printed with a proposed id (its name in kebab-case; when
taken, the name with its equipment, then its category, then a number), its
facts mapped onto ours and its wger variation group's id where we have one.
A kept one goes into a draft with `"wger": <id>`, and tools/merge.py records
it in tools/data/wger-ids.json. A skipped one is recorded there under
"removed" and in tools/data/removed.json, so it is never offered again.

crossref reads free-exercise-db (public domain) and ExerciseDB's list
(hasaneyldrm/exercises-dataset) for names and facts only, their texts and
media dropped as they download, and prints exercises both name that we
don't, and where free-exercise-db's level or mechanic differs from ours.
They disagree with each other often: prompts to look, never a source.
"""

import argparse
import json
import re
import sys
import time
import unicodedata
import urllib.request

import library
import merge

API = "https://wger.de/api/v2/exerciseinfo/"
ENGLISH = 2
PAGE = 100
PAUSE_SECONDS = 1.0
AGENT = "exercise list tools"
CACHE = library.BUILD / "wger-exercises.json"
PREVIOUS = library.BUILD / "wger-exercises.previous.json"
CROSSREF = library.BUILD / "exercise-crossref.json"

# wger's ids onto ours. An id missing here is printed, to be added.
WGER_EQUIPMENT = {1: "barbell", 2: "ez-bar", 3: "dumbbell", 4: "gym-mat", 5: "swiss-ball", 6: "pull-up-bar",
                  7: "bodyweight", 8: "bench", 9: "incline-bench", 10: "kettlebell", 11: "resistance-band",
                  12: "cable"}
WGER_CATEGORIES = {8: "arms", 9: "legs", 10: "abs", 11: "chest", 12: "back", 13: "shoulders", 14: "calves",
                   15: "cardio"}
WGER_MUSCLES = {1: "biceps", 2: "shoulders", 3: "serratus", 4: "chest", 5: "triceps", 6: "abs", 7: "calves",
                8: "glutes", 9: "traps", 10: "quads", 11: "hamstrings", 12: "lats", 13: "brachialis",
                14: "obliques", 15: "soleus"}

LISTS = {
    "free-exercise-db": "https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/dist/exercises.json",
    "exercisedb": "https://raw.githubusercontent.com/hasaneyldrm/exercises-dataset/main/data/exercises.json",
}
# Words that name the same thing, for matching names across lists.
SAME = [
    (r"pull[- ]?ups?|pullups?", "pullup"), (r"chin[- ]?ups?|chinups?", "chinup"), (r"push[- ]?ups?|pushups?|press[- ]?ups?", "pushup"),
    (r"sit[- ]?ups?", "situp"), (r"step[- ]?ups?", "stepup"), (r"pull[- ]?downs?", "pulldown"), (r"push[- ]?downs?", "pushdown"),
    (r"dead[- ]?lifts?", "deadlift"), (r"romanian deadlift|rdl", "rdl"), (r"skull ?crushers?|lying triceps extension", "skullcrusher"),
    (r"military press|overhead press|shoulder press|ohp", "ohp"), (r"triceps?", "triceps"), (r"biceps?", "biceps"),
    (r"flyes?|flys?|flies", "fly"), (r"one[- ]arm(ed)?|single[- ]arm", "singlearm"), (r"one[- ]leg(ged)?|single[- ]leg", "singleleg"),
    (r"close[- ]grip|narrow grip", "closegrip"), (r"bent[- ]over", "bentover"), (r"lateral raises?|side lateral raises?", "lateralraise"),
]
GEAR = [
    (r"smith( machine)?", "smith-machine"), (r"trap bar|hex bar", "trap-bar"), (r"ez[- ]?bar|sz[- ]?bar", "ez-bar"),
    (r"barbells?", "barbell"), (r"dumbbells?", "dumbbell"), (r"kettlebells?", "kettlebell"), (r"cables?|rope", "cable"),
    (r"bands?|banded", "resistance-band"), (r"lever|machine|leverage|sled", "machine"), (r"landmine", "landmine"),
    (r"plates?", "plate"), (r"medicine ball", "medicine-ball"),
]
STOP = {"the", "a", "an", "with", "on", "of", "to", "and", "in", "for", "s", "grip", "standing", "exercise", "version"}


def slug(name):
    """A name as an id: lower case, plain letters, words joined by hyphens.
    "Dumbbell farmer's carry" is "dumbbell-farmers-carry"."""
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    text = text.replace("'", "").replace("’", "").replace("&", " and ")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-") or "exercise"


def propose_id(name, equipment, category, taken):
    """The name's slug; when taken, with its equipment, then its category, then a number."""
    base = slug(name)
    candidates = [base] + [f"{base}-{slug(e)}" for e in equipment] + ([f"{base}-{slug(category)}"] if category else [])
    found = next((c for c in candidates if c not in taken), None)
    number = 2
    while found is None:
        found = f"{base}-{number}" if f"{base}-{number}" not in taken else None
        number += 1
    return found


def taken_ids():
    """Every id in use or ever handed out: the list's, wger's table's, removed and renamed ones."""
    table = library.data("wger-ids.json")
    removed = library.data("removed.json")
    return ({e["id"] for e in library.load()["exercises"]} | set(table["wger"].values())
            | set(table["removed"].values()) | set(table["renamed"]) | set(removed["removed"]))


def mapped(mapping, ids, unknown, kind):
    for i in ids:
        if i not in mapping:
            unknown.add(f"{kind} {i}")
    return [mapping[i] for i in ids if i in mapping]


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def fetch_wger():
    """wger's English exercises by wger id: name, aliases and facts mapped onto ours."""
    found, unknown, url = {}, set(), f"{API}?limit={PAGE}&offset=0"
    while url:
        page = fetch(url)
        for item in page["results"]:
            english = [t for t in item.get("translations", []) if t.get("language") == ENGLISH]
            if not english:
                continue
            name = " ".join(english[0]["name"].split())
            # wger users' own copies ("Romanian Deadlift (Custom)") duplicate the real ones.
            if not name or name.lower().endswith("(custom)"):
                continue
            category = (item.get("category") or {}).get("id")
            found[str(item["id"])] = {
                "name": name,
                "aliases": sorted({" ".join(a["alias"].split()) for a in english[0].get("aliases", []) if a.get("alias")}),
                "category": mapped(WGER_CATEGORIES, [category], unknown, "category")[0] if category in WGER_CATEGORIES else None,
                "muscles": mapped(WGER_MUSCLES, [m["id"] for m in item.get("muscles", [])], unknown, "muscle"),
                "secondary": mapped(WGER_MUSCLES, [m["id"] for m in item.get("muscles_secondary", [])], unknown, "muscle"),
                "equipment": mapped(WGER_EQUIPMENT, [e["id"] for e in item.get("equipment", [])], unknown, "equipment"),
                "variation_group": item.get("variation_group"),
            }
            if category and category not in WGER_CATEGORIES:
                unknown.add(f"category {category} ({item['category'].get('name')})")
        url = page.get("next")
        if url:
            time.sleep(PAUSE_SECONDS)
    return found, unknown


def report(fetched, previous, table, taken):
    """Lines for triage: new in wger, gone from it, renamed there since the last run."""
    known = {**table["wger"], **table["removed"]}
    lines = []
    new = sorted((w for w in fetched if w not in known), key=int)
    for w in new:
        e = fetched[w]
        proposed = propose_id(e["name"], e["equipment"], e["category"], taken)
        taken.add(proposed)
        group = table["groups"].get(e["variation_group"] or "")
        lines.append(f"+ wger {w} {e['name']!r} -> {proposed}: {e['category']}, muscles {e['muscles']}"
                     f" / {e['secondary']}, equipment {e['equipment']}"
                     + (f", aliases {e['aliases']}" if e["aliases"] else "") + (f", group {group}" if group else ""))
    for w in sorted((w for w in table["wger"] if w not in fetched), key=int):
        lines.append(f"- wger {w} is gone from wger: {table['wger'][w]} stays in the list (retire it only if it is junk)")
    for w in sorted((w for w in fetched if w in previous and previous[w]["name"] != fetched[w]["name"]), key=int):
        ours = known.get(w, "new")
        lines.append(f"~ wger {w} renamed there: {previous[w]['name']!r} -> {fetched[w]['name']!r} ({ours})")
    return new, lines


def cmd_list(args):
    fetched, unknown = fetch_wger()
    library.BUILD.mkdir(exist_ok=True)
    previous = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    if CACHE.exists():
        CACHE.replace(PREVIOUS)
    CACHE.write_text(json.dumps(fetched, ensure_ascii=False), encoding="utf-8")
    table = library.data("wger-ids.json")
    new, lines = report(fetched, previous, table, taken_ids())
    print("\n".join(lines))
    for u in sorted(unknown):
        print(f"! wger {u} has no value of ours: add it to wger_new.py's WGER_ maps")
    print(f"{len(fetched)} wger exercises, {len(new)} new to the list")
    return 0


def cmd_skip(args):
    """Records a triaged-away wger exercise under the id it would have had."""
    if not CACHE.exists():
        sys.exit("run tools/wger_new.py first: the name comes from its cache")
    e = json.loads(CACHE.read_text(encoding="utf-8")).get(args.wger)
    table = library.data("wger-ids.json")
    if e is None or args.wger in table["wger"] or args.wger in table["removed"]:
        sys.exit(f"wger {args.wger} is not a new exercise in the last fetch")
    proposed = propose_id(e["name"], e["equipment"], e["category"], taken_ids())
    table["removed"][args.wger] = proposed
    (library.DATA / "wger-ids.json").write_text(merge.wger_ids_text(table), encoding="utf-8")
    removed = library.data("removed.json")
    removed["removed"] = dict(sorted({**removed["removed"], proposed: args.why}.items()))
    (library.DATA / "removed.json").write_text(json.dumps(removed, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wger {args.wger} ({e['name']}) recorded as {proposed}: {args.why}")
    return 0


def name_key(name, gear=""):
    """A name as a matching key: its movement words (singular, synonyms joined) and its equipment."""
    n = name.lower()
    equipment = set()
    for pattern, ours in GEAR:
        for text in (n, gear.lower()):
            if re.search(rf"\b({pattern})\b", text):
                equipment.add(ours)
        n = re.sub(rf"\b({pattern})\b", " ", n)
    for pattern, ours in SAME:
        n = re.sub(rf"\b({pattern})\b", f" {ours} ", n)
    tokens = {t[:-1] if len(t) > 4 and t.endswith("s") and not t.endswith("ss") else t for t in re.findall(r"[a-z0-9]+", n)}
    return frozenset(tokens - STOP), frozenset(equipment)


def fetch_lists():
    """Both lists, names and facts only (their texts and media are dropped as they arrive), cached."""
    if CROSSREF.exists():
        return json.loads(CROSSREF.read_text(encoding="utf-8"))
    found = {}
    for name, url in LISTS.items():
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=120) as r:
            items = json.load(r)
        found[name] = [{"name": i.get("name", ""), "equipment": i.get("equipment") or "",
                        "level": i.get("level"), "mechanic": i.get("mechanic")} for i in items]
    CROSSREF.parent.mkdir(parents=True, exist_ok=True)
    CROSSREF.write_text(json.dumps(found, ensure_ascii=False), encoding="utf-8")
    return found


def cmd_crossref(args):
    lists = fetch_lists()
    entries = {e["id"]: e for e in library.load()["exercises"] if not e.get("retired")}
    ours = {}
    for i, e in entries.items():
        for name in [e["name"], *e["aliases"]]:
            ours.setdefault(name_key(name, " ".join(e["equipment"]))[0], set()).add(i)
    keyed = {list_name: {} for list_name in lists}
    for list_name, items in lists.items():
        for item in items:
            keyed[list_name].setdefault(name_key(item["name"], item["equipment"])[0], item)
    both = set(keyed["free-exercise-db"]) & set(keyed["exercisedb"])
    missing = sorted(k for k in both if k and k not in ours)
    print(f"Named by both lists but not by us ({len(missing)}): candidates for a new entry or an alias")
    for k in missing[: args.limit]:
        print(f"  {keyed['free-exercise-db'][k]['name']}  /  {keyed['exercisedb'][k]['name']}")
    print("\nWhere free-exercise-db's level or mechanic differs from ours (hints; CONVENTIONS.md decides):")
    shown = 0
    for k, ids in ours.items():
        theirs = keyed["free-exercise-db"].get(k)
        if not theirs or shown >= args.limit:
            continue
        for i in ids:
            e = entries[i]
            level = {"expert": "advanced"}.get(theirs["level"], theirs["level"])
            diff = [f"level {e.get('level')} vs {level}"] if level and level != e.get("level") else []
            if theirs["mechanic"] and e.get("mechanic") and theirs["mechanic"] != e.get("mechanic"):
                diff.append(f"mechanic {e.get('mechanic')} vs {theirs['mechanic']}")
            if diff:
                shown += 1
                print(f"  {i} ({e['name']}): " + "; ".join(diff))
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command")
    s = sub.add_parser("skip")
    s.add_argument("wger")
    s.add_argument("why", help='"merged into <id>" or "dropped: why"')
    c = sub.add_parser("crossref")
    c.add_argument("--limit", type=int, default=60)
    args = parser.parse_args(argv)
    return {"skip": cmd_skip, "crossref": cmd_crossref}.get(args.command, cmd_list)(args)


if __name__ == "__main__":
    sys.exit(main())
