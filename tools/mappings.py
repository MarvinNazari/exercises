"""mappings/: other apps' exercise ids matched to the list's ids, one file per app.

    python3 tools/mappings.py           # check every mapping against exercises.json
    python3 tools/mappings.py --format  # also rewrite them in their layout (sorted, one id per line)

A file maps the app's own id for an exercise to the list's id: `{"<their id>": {"id": "<our id>"}}`.
An exercise is in the file only when it is the same exercise as the list's entry: same movement, same
equipment, same variant, the same number of implements. One with no such entry is left out, and a
reader shows it by the app's own name.
"""

import argparse
import json
import pathlib
import sys

import library

FOLDER = library.ROOT / "mappings"
HEADER = ("format", "source", "licence", "exercises")


def files(folder=FOLDER):
    return sorted(pathlib.Path(folder).glob("*.json"))


def load(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def dumps(mapping):
    header = {k: mapping[k] for k in HEADER if k != "exercises" and k in mapping}
    rows = [
        f"  {json.dumps(key)}:" + json.dumps(mapping["exercises"][key], ensure_ascii=False, separators=(",", ":"))
        for key in sorted(mapping["exercises"])
    ]
    text = json.dumps(header, ensure_ascii=False, indent=1)[:-2]
    return text + ',\n "exercises": {\n' + ',\n'.join(rows) + '\n }\n}\n'


def problems(mapping, lib, name="mapping"):
    """Every problem with one mapping against the list, as lines; empty when it may go."""
    found = []
    if mapping.get("format") != 1:
        found.append(f"{name}: format must be 1")
    for key in ("source", "licence"):
        if not isinstance(mapping.get(key), str) or not mapping[key].strip():
            found.append(f"{name}: {key} is missing")
    rows = mapping.get("exercises")
    if not isinstance(rows, dict) or not rows:
        return found + [f"{name}: exercises is missing or empty"]
    entries = library.by_id(lib)
    for key, row in rows.items():
        where = f"{name} {key}"
        if not key.strip() or key != key.strip():
            found.append(f"{where}: an id has no surrounding spaces")
        if not isinstance(row, dict) or set(row) != {"id"}:
            found.append(f"{where}: a row has an id and nothing else")
            continue
        entry = entries.get(row["id"])
        if entry is None:
            found.append(f"{where}: {row['id']!r} is not in exercises.json")
        elif entry.get("retired"):
            found.append(f"{where}: {row['id']} is retired")
    return found


def layout_problems(path):
    path = pathlib.Path(path)
    return [] if path.read_text(encoding="utf-8") == dumps(load(path)) else [
        f"mappings/{path.name}: not in its layout; run python3 tools/mappings.py --format"
    ]


def all_problems(lib, folder=FOLDER, layout=True):
    """Every problem in every mapping file."""
    found = []
    for path in files(folder):
        found += problems(load(path), lib, f"mappings/{path.name}")
        if layout:
            found += layout_problems(path)
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--format", action="store_true", help="rewrite the mappings in their layout")
    args = parser.parse_args(argv)
    if args.format:
        for path in files():
            path.write_text(dumps(load(path)), encoding="utf-8")
    found = all_problems(library.load())
    print("\n".join(found) if found else "clean")
    for path in files():
        print(f"mappings/{path.name}: {len(load(path).get('exercises', {}))} exercises")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
