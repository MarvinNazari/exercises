#!/usr/bin/env python3
"""Checks exercises.json against every rule a script can judge.

    python3 tools/check.py                    # the list as it is
    python3 tools/check.py --draft d.json     # the list with a draft merged in (nothing is written)
    python3 tools/check.py --wger             # also: no run of seven words shared with wger's text
    python3 tools/check.py descriptions       # fetch wger's texts into .build/ for --wger

The rules: the header and its values; every entry's fields and their allowed
values (tools/lists.py); the naming rule, banned words, word counts and
per-side wording of CONVENTIONS.md; no two entries sharing a name or alias;
group sizes; alternatives that are real, live, counted the same way and never
the entry itself; the file in its one layout; the schema up to date and, with
the jsonschema package, the file valid against it. Against the latest release
tag: no id gone, no retired entry brought back, no older (generated,
revision).

--wger needs the cache (`descriptions`, serial, a second between pages; wger
is a free service). It is local only: the texts are never committed.
"""

import argparse
import collections
import datetime
import json
import re
import sys
import time
import urllib.request

import hevy
import library
import lists
import schema as schema_tool

API = "https://wger.de/api/v2/exerciseinfo/"
ENGLISH = 2
PAUSE_SECONDS = 1.0
CACHE = library.BUILD / "wger-descriptions.json"

# Words a how-to never uses: training advice, cues, tempo, safety and benefit claims.
BANNED = re.compile(
    r"\b(squeez\w*|engag\w*|slow(ly)?|controll?ed|breath\w*|inhale|exhale|reps? of|sets\b|sets? of|kg|lbs?|"
    r"injur\w*|(?<!the )\bsafety\b(?! (handles?|levers?|pins|bars?|stops?|catch\w*|arms))|\bsafe(ly)?\b|avoid|"
    r"should|make sure|tempo|explosive\w*|burn|tone|activate|target\w*|pain)\b", re.I)
# Swim drills are about breathing: there it is the movement itself.
BREATHING_ALLOWED = {"endurance"}
MIN_WORDS, MAX_WORDS = 35, 100
SHARED_RUN = 7
HOW_TO = re.compile(r"\*\*Setup\.\*\* (.*)\n\n\*\*Movement\.\*\* (.*)\n\n\*\*Keep steady\.\*\* (.*)", re.S)


def words(text):
    return re.findall(r"[a-z']+", text.lower().replace("-", " "))


def runs(text, n=SHARED_RUN):
    w = words(text)
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def problems(entry, wger_text=""):
    """Everything wrong with one entry on its own, as short notes; empty when it follows the rules."""
    p = []
    missing = [k for k in lists.REQUIRED if k not in entry]
    if missing:
        p.append(f"missing {missing}")
    if not re.fullmatch(lists.ID, entry.get("id", "")):
        p.append(f"id {entry.get('id')!r}")
    if entry.get("category") not in lists.CATEGORIES:
        p.append(f"category {entry.get('category')}")
    if not entry.get("muscles") or not set(entry["muscles"] + entry.get("secondary", [])) <= set(lists.MUSCLES):
        p.append("muscles")
    if not entry.get("equipment") or not set(entry["equipment"]) <= set(lists.EQUIPMENT):
        p.append("equipment")
    if entry.get("measure") not in lists.MEASURES:
        p.append(f"measure {entry.get('measure')}")
    if not isinstance(entry.get("per_side"), bool):
        p.append("per_side is not true or false")
    if entry.get("level") not in lists.LEVELS:
        p.append(f"level {entry.get('level')}")
    if entry.get("mechanic") not in (None, *lists.MECHANICS):
        p.append(f"mechanic {entry.get('mechanic')}")
    if entry.get("mechanic") and entry.get("measure") in lists.NO_MECHANIC:
        p.append("a hold, stretch or cardio has no mechanic")
    if entry.get("pattern") not in lists.PATTERNS:
        p.append(f"pattern {entry.get('pattern')}")
    group = entry.get("variation_group")
    if group is not None and not re.fullmatch(lists.ID, group):
        p.append(f"variation_group {group}")
    if "implements" in entry and entry["implements"] != 2:
        p.append("implements is 2 or left out")
    if "retired" in entry and entry["retired"] is not True:
        p.append("retired is true or left out")
    name = entry.get("name", "")
    bracket = re.search(r"\(([^)]*)\)$", name)
    if bracket and bracket[1] not in lists.BRACKETS:
        p.append(f'bracket "{bracket[1]}"')
    if re.search(r"\b(left|right)\b", name, re.I):
        p.append("side in the name")
    for alias in entry.get("aliases", []):
        if alias.lower().rstrip("s") == name.lower().rstrip("s"):
            p.append(f"alias is the name: {alias}")
    m = HOW_TO.fullmatch(entry.get("how_to") or "")
    if not m:
        p.append("how_to is not Setup / Movement / Keep steady")
        return p
    text = " ".join(m.groups())
    n = len(text.split())
    if not MIN_WORDS <= n <= MAX_WORDS:
        p.append(f"{n} words")
    banned = sorted({b[0].lower() for b in BANNED.finditer(text)})
    if entry.get("category") in BREATHING_ALLOWED:
        banned = [b for b in banned if not b.startswith(("breath", "inhale", "exhale"))]
    if banned:
        p.append(f"words {banned}")
    if entry.get("per_side") and not re.search(r"switch|each side|Alternate", text):
        p.append("per side, but the movement doesn't say how sides go")
    shared = runs(text) & runs(wger_text)
    if shared:
        p.append(f"shares wger's wording: {sorted(shared)[0]}")
    return p


def header_problems(lib):
    p = []
    if list(lib) != lists.HEADER:
        p.append(f"header {list(lib)}, expected {lists.HEADER}")
    if lib.get("format") != lists.FORMAT:
        p.append(f"format {lib.get('format')}, expected {lists.FORMAT}")
    try:
        datetime.date.fromisoformat(lib.get("generated", ""))
    except (TypeError, ValueError):
        p.append(f"generated {lib.get('generated')!r} is not a date")
    revision = lib.get("revision")
    if not isinstance(revision, int) or isinstance(revision, bool) or revision < 1:
        p.append(f"revision {revision!r}, a whole number from 1")
    if not isinstance(lib.get("licence"), str) or not lib["licence"].strip():
        p.append("no licence")
    return p


def library_problems(lib):
    """Rules across entries: ids, names and aliases, groups, alternatives."""
    p = []
    exercises = lib.get("exercises", [])
    count = collections.Counter(e.get("id") for e in exercises)
    p += [f"id {i} appears {n} times" for i, n in count.items() if n > 1]
    live = [e for e in exercises if not e.get("retired")]
    live_ids = {e["id"] for e in live}
    by_id = {e["id"]: e for e in exercises}
    names = collections.defaultdict(set)
    aliases = collections.defaultdict(set)
    for e in live:
        names[e["name"].lower()].add(e["id"])
        for a in e["aliases"]:
            aliases[a.lower()].add(e["id"])
    p += [f"name shared: {n} {sorted(i)}" for n, i in names.items() if len(i) > 1]
    p += [f"alias {a} is on {sorted(i)}" for a, i in aliases.items() if len(i) > 1]
    p += [f"alias {a} is another exercise's name" for a, i in aliases.items() if a in names and names[a] != i]
    groups = collections.defaultdict(list)
    for e in live:
        if e.get("variation_group"):
            groups[e["variation_group"]].append(e["id"])
    low, high = lists.GROUP_SIZE
    p += [f"group {g} has {len(m)} members ({low} to {high})" for g, m in groups.items() if not low <= len(m) <= high]
    for e in exercises:
        given = e.get("alternatives", [])
        if "alternatives" in e and not given:
            p.append(f"{e['id']}: an empty alternatives list is left out")
        if len(given) > lists.MAX_ALTERNATIVES:
            p.append(f"{e['id']}: {len(given)} alternatives, at most {lists.MAX_ALTERNATIVES}")
        if len(set(given)) != len(given):
            p.append(f"{e['id']}: an alternative is named twice")
        if e["id"] in given:
            p.append(f"{e['id']}: is its own alternative")
        bad = [a for a in given if a not in live_ids]
        if bad:
            p.append(f"{e['id']}: alternatives not in the list or retired: {bad}")
        if e.get("measure") in lists.COUNTED:
            other = [a for a in given if a in by_id and lists.COUNTED.get(by_id[a].get("measure")) != lists.COUNTED[e["measure"]]]
            if other:
                p.append(f"{e['id']}: alternatives counted another way (reps, time, distance): {other}")
    removed = library.data("removed.json")
    gone = set(removed["removed"]) & set(by_id)
    if gone:
        p.append(f"ids taken out before the first release are back: {sorted(gone)[:10]}")
    renamed = set(library.data("wger-ids.json").get("renamed", {})) & set(by_id)
    if renamed:
        p.append(f"ids renamed before the first release are back: {sorted(renamed)[:10]}")
    return p


def release_problems(lib, released):
    """Against the latest release: no id gone, no retired entry brought back, nothing older."""
    if released is None:
        return []
    p = []
    now = {e["id"]: e for e in lib.get("exercises", [])}
    gone = sorted({e["id"] for e in released["exercises"]} - set(now))
    if gone:
        p.append(f"ids in the last release are gone (retire them instead): {gone[:10]}")
    back = sorted(e["id"] for e in released["exercises"] if e.get("retired") and e["id"] in now and not now[e["id"]].get("retired"))
    if back:
        p.append(f"retired in the last release, live again (retired only goes from false to true): {back[:10]}")
    if (lib.get("generated", ""), lib.get("revision", 0)) < (released["generated"], released["revision"]):
        p.append(f"(generated, revision) is below the last release's ({released['generated']}, {released['revision']})")
    return p


def layout_problems(path):
    text = path.read_text(encoding="utf-8")
    try:
        lib = json.loads(text)
    except ValueError as error:
        return [f"{path.name} does not decode: {error}"]
    return [] if library.dumps(lib) == text else [f"{path.name} is not in its layout: run tools/merge.py --format"]


def schema_problems(lib):
    p = []
    built = schema_tool.text()
    if not library.SCHEMA.exists() or library.SCHEMA.read_text(encoding="utf-8") != built:
        p.append("exercises.schema.json is out of date: run tools/schema.py")
    try:
        import jsonschema
    except ImportError:
        print("note: jsonschema is not installed, the schema check is skipped (pip install jsonschema)")
        return p
    validator = jsonschema.Draft202012Validator(json.loads(built))
    for error in sorted(validator.iter_errors(lib), key=lambda e: list(e.path))[:20]:
        p.append(f"schema: {'/'.join(map(str, error.path))}: {error.message}")
    return p


def wger_texts(extra=None):
    """wger's descriptions by our id, from the cache; extra: our id -> wger id of a draft's new entries."""
    if not CACHE.exists():
        sys.exit("no wger texts cached: run tools/check.py descriptions first")
    cached = json.loads(CACHE.read_text(encoding="utf-8"))
    ids = library.data("wger-ids.json")
    ours = {int(w): i for w, i in {**ids["removed"], **ids["wger"]}.items()}
    ours |= {int(w): i for i, w in (extra or {}).items()}
    return {ours[int(w)]: text for w, text in cached.items() if int(w) in ours}


def with_draft(lib, draft):
    entries = {e["id"]: e for e in lib["exercises"]}
    for e in draft:
        entries[e["id"]] = {k: v for k, v in e.items() if k not in ("flag", "suggest", "wger")}
    return {**lib, "exercises": sorted(entries.values(), key=lambda e: e["id"])}


def run(lib, released=None, texts=None, only=None, path=None):
    """Every problem, as lines; empty when the list may go."""
    texts = texts or {}
    p = header_problems(lib)
    for e in lib.get("exercises", []):
        if only is not None and e.get("id") not in only:
            continue
        found = problems(e, texts.get(e.get("id"), ""))
        p += [f"{e.get('id')} ({e.get('name')}): " + "; ".join(found)] if found else []
    p += library_problems(lib)
    p += release_problems(lib, released)
    if path is not None:
        p += layout_problems(path)
    return p


def cmd_descriptions():
    """wger's English descriptions by wger id, serially, a second apart, into .build/."""
    found, url = {}, f"{API}?language={ENGLISH}&limit=100"
    while url:
        request = urllib.request.Request(url, headers={"User-Agent": "exercise list tools", "Accept": "application/json"})
        with urllib.request.urlopen(request, timeout=60) as response:
            page = json.load(response)
        for item in page["results"]:
            texts = [t.get("description") or "" for t in item.get("translations", []) if t.get("language") == ENGLISH]
            if texts:
                found[str(item["id"])] = re.sub(r"<[^>]+>", " ", " ".join(texts))
        url = page.get("next")
        if url:
            time.sleep(PAUSE_SECONDS)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(found, ensure_ascii=False), encoding="utf-8")
    print(f"{len(found)} descriptions cached in {CACHE.relative_to(library.ROOT)}")
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["descriptions"]:
        return cmd_descriptions()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--draft", help="a JSON list of entries to check as if merged")
    parser.add_argument("--wger", action="store_true", help="also check against wger's cached texts")
    args = parser.parse_args(argv)
    lib = library.load()
    only, extra = None, {}
    if args.draft:
        draft = library.load(args.draft)
        extra = {e["id"]: e["wger"] for e in draft if e.get("wger")}
        lib = with_draft(lib, draft)
        only = {e["id"] for e in draft}
    tag = library.latest_tag()
    released = library.at(tag) if tag else None
    texts = wger_texts(extra) if args.wger else None
    p = run(lib, released, texts, only, path=None if args.draft else library.FILE)
    p += schema_problems(lib)
    if not args.draft and hevy.FILE.exists():
        p += hevy.problems(hevy.load(), lib) + hevy.layout_problems()
    live = sum(1 for e in lib["exercises"] if not e.get("retired"))
    print("\n".join(p) if p else "clean")
    print(f"{len(lib['exercises'])} exercises ({live} live, {len(lib['exercises']) - live} retired)"
          + (f", checked against release {tag}" if tag else ", no release tag yet")
          + (", with wger's texts" if args.wger else ""))
    return 1 if p else 0


if __name__ == "__main__":
    sys.exit(main())
