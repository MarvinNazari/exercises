#!/usr/bin/env python3
"""Finds Garmin exercises that mappings/garmin.json has not been checked against, for matching.

    python3 tools/garmin_new.py            # fetch Garmin's table, print what is new or gone there
    python3 tools/garmin_new.py unmatched  # every Garmin exercise without a match, to read after the list grew
    python3 tools/garmin_new.py seen       # the new ones are read: matched in the mapping, or left out

Garmin numbers its strength exercises in the FIT profile, which its own SDK holds
(github.com/garmin/fit-javascript-sdk, src/profile.js, public). The key of an exercise is
"<exercise_category>:<exercise_name>", as in the mapping.

Match an exercise only when it is the same as the list's entry (README.md, Mappings), add the row to
mappings/garmin.json by hand, then run `seen`. tools/data/garmin-seen.json keeps the numbers read so
far. Garmin's names are printed here and never written to the repo.
"""

import json
import re
import sys
import urllib.request

import library
import mappings

PROFILE = "https://raw.githubusercontent.com/garmin/fit-javascript-sdk/main/src/profile.js"
MAPPING = mappings.FOLDER / "garmin.json"
SEEN = library.DATA / "garmin-seen.json"
AGENT = "exercise list tools"
BLOCK = re.compile(r"^\s*(\w+): \{\s*$")
ROW = re.compile(r'^\s*(\d+): "(\w+)",')
SUFFIX = "ExerciseName"


def table(profile):
    """Garmin's exercises in profile.js, `{"0:1": ("benchPress", "barbellBenchPress")}`."""
    blocks, rows = {}, None
    for line in profile.splitlines():
        block, row = BLOCK.match(line), ROW.match(line)
        if block:
            rows = blocks.setdefault(block[1], {})
        elif row and rows is not None:
            rows[int(row[1])] = row[2]
        elif line.strip().startswith("}"):
            rows = None
    found = {}
    for number, category in blocks.get("exerciseCategory", {}).items():
        for exercise, name in blocks.get(category + SUFFIX, {}).items():
            found[f"{number}:{exercise}"] = (category, name)
    return found


def order(key):
    return tuple(int(n) for n in key.split(":"))


def seen_keys(seen):
    return {f"{category}:{n}" for category, numbers in seen["seen"].items() for n in numbers}


def seen_text(about, keys):
    """tools/data/garmin-seen.json in its layout: one category per line."""
    categories = {}
    for key in sorted(keys, key=order):
        category, n = order(key)
        categories.setdefault(category, []).append(n)
    rows = [f'  "{category}": {json.dumps(numbers)}' for category, numbers in categories.items()]
    return '{\n "about": ' + json.dumps(about) + ',\n "seen": {\n' + ",\n".join(rows) + "\n }\n}\n"


def fetch():
    request = urllib.request.Request(PROFILE, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        found = table(response.read().decode("utf-8"))
    if len(found) < 1000:
        sys.exit(f"only {len(found)} exercises read from Garmin's profile: its layout changed, fix table()")
    return found


def show(title, keys, garmin):
    print(f"{title}: {len(keys)}")
    for key in sorted(keys, key=order):
        print(f"  {key}  " + (" / ".join(garmin[key]) if key in garmin else "(no longer in the table)"))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["unmatched"], ["seen"]):
        sys.exit(__doc__)
    garmin = fetch()
    seen = library.data(SEEN.name)
    before = seen_keys(seen)
    matched = set(mappings.load(MAPPING)["exercises"])
    print(f"{len(garmin)} exercises at Garmin, {len(matched)} matched")
    if argv == ["unmatched"]:
        show("Without a match", set(garmin) - matched, garmin)
    elif argv == ["seen"]:
        SEEN.write_text(seen_text(seen["about"], before | set(garmin)), encoding="utf-8")
        print(f"{len(set(garmin) - before)} new ones recorded as read")
    else:
        show("New", set(garmin) - before, garmin)
        show("Gone, but matched", matched - set(garmin), garmin)
    return 0


if __name__ == "__main__":
    sys.exit(main())
