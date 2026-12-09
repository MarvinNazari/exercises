"""hevy.json: Hevy's built-in exercise templates matched to the list's ids.

    python3 tools/hevy.py           # check hevy.json against exercises.json
    python3 tools/hevy.py --format  # also rewrite it in its layout (sorted, one template per line)

A template is in the file only when it is the same exercise as the list's entry: same movement,
same equipment, same variant. A template with no such entry is left out, and a reader shows it by
Hevy's title. `implements` is written only when the template differs from the entry (one kettlebell
on an entry for two dumbbells): Hevy logs the combined weight, so a reader divides by it.
"""

import argparse
import json
import pathlib
import re
import sys

import library

FILE = library.ROOT / "hevy.json"
TEMPLATE_ID = re.compile(r"^[0-9A-Z]{8}$")
HEADER = ("format", "source", "licence", "templates")


def load(path=FILE):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def dumps(hevy):
    header = {k: hevy[k] for k in HEADER if k != "templates" and k in hevy}
    rows = [
        f"  {json.dumps(key)}:" + json.dumps(hevy["templates"][key], ensure_ascii=False, separators=(",", ":"))
        for key in sorted(hevy["templates"])
    ]
    text = json.dumps(header, ensure_ascii=False, indent=1)[:-2]
    return text + ',\n "templates": {\n' + ',\n'.join(rows) + '\n }\n}\n'


def problems(hevy, lib):
    """Every problem with hevy.json against the list, as lines; empty when it may go."""
    found = []
    if hevy.get("format") != 1:
        found.append("hevy.json: format must be 1")
    for key in ("source", "licence"):
        if not isinstance(hevy.get(key), str) or not hevy[key].strip():
            found.append(f"hevy.json: {key} is missing")
    templates = hevy.get("templates")
    if not isinstance(templates, dict) or not templates:
        return found + ["hevy.json: templates is missing or empty"]
    entries = library.by_id(lib)
    titles = {}
    for key, row in templates.items():
        where = f"hevy.json {key}"
        if not TEMPLATE_ID.match(key):
            found.append(f"{where}: not a Hevy template id (8 upper-case letters and digits)")
        if not isinstance(row, dict) or set(row) - {"id", "title", "implements"}:
            found.append(f"{where}: a template has id, title and, when it differs, implements")
            continue
        title = row.get("title")
        if not isinstance(title, str) or not title.strip():
            found.append(f"{where}: title is missing")
        elif title in titles:
            found.append(f"{where}: title {title!r} is also on {titles[title]}")
        else:
            titles[title] = key
        entry = entries.get(row.get("id"))
        if entry is None:
            found.append(f"{where}: {row.get('id')!r} is not in exercises.json")
            continue
        if entry.get("retired"):
            found.append(f"{where}: {row['id']} is retired")
        if "implements" in row:
            if row["implements"] not in (1, 2):
                found.append(f"{where}: implements is 1 or 2")
            elif row["implements"] == entry.get("implements", 1):
                found.append(f"{where}: implements {row['implements']} is the entry's own; leave it out")
    return found


def layout_problems(path=FILE):
    hevy = load(path)
    return [] if pathlib.Path(path).read_text(encoding="utf-8") == dumps(hevy) else [
        "hevy.json: not in its layout; run python3 tools/hevy.py --format"
    ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--format", action="store_true", help="rewrite hevy.json in its layout")
    args = parser.parse_args(argv)
    hevy = load()
    if args.format:
        FILE.write_text(dumps(hevy), encoding="utf-8")
    found = problems(hevy, library.load()) + layout_problems()
    print("\n".join(found) if found else "clean")
    print(f"{len(hevy.get('templates', {}))} Hevy templates")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
