"""Reads and writes exercises.json in its one layout, and reads it at a git tag.

The layout: the header indented by one space, then one exercise per line,
sorted by id, fields in lists.ORDER. Writing a file that was read gives the
same bytes, so a diff shows only what changed.
"""

import json
import pathlib
import re
import subprocess

import lists

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILE = ROOT / "exercises.json"
TXT = ROOT / "exercises.txt"
CHANGELOG = ROOT / "CHANGELOG.md"
SCHEMA = ROOT / "exercises.schema.json"
DATA = ROOT / "tools/data"
BUILD = ROOT / ".build"
TAG = re.compile(r"^\d{4}-\d{2}-\d{2}\.\d+$")


def load(path=FILE):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def ordered(entry):
    known = {k: entry[k] for k in lists.ORDER if k in entry}
    return known | {k: v for k, v in entry.items() if k not in known}


def dumps(library):
    header = {k: v for k, v in library.items() if k != "exercises"}
    exercises = sorted(library["exercises"], key=lambda e: e["id"])
    lines = [json.dumps(ordered(e), ensure_ascii=False, separators=(",", ":")) for e in exercises]
    text = json.dumps(header, ensure_ascii=False, indent=1)[:-2]
    return text + ',\n "exercises": [\n  ' + ',\n  '.join(lines) + '\n ]\n}\n'


def save(library, path=FILE):
    pathlib.Path(path).write_text(dumps(library), encoding="utf-8")


def git(*args, check=True):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=check)


def latest_tag():
    """The latest release tag (<date>.<revision>), or None before the first."""
    return newest(git("tag", "--list").stdout.split())


def newest(tags):
    """The newest of the release tags among `tags`: the later date, then the higher revision."""
    tags = [t for t in tags if TAG.match(t)]
    if not tags:
        return None
    return max(tags, key=lambda t: (t.split(".")[0], int(t.split(".")[1])))


def at(ref, path="exercises.json"):
    """A file's JSON at a git ref, or None when it isn't there."""
    shown = git("show", f"{ref}:{path}", check=False)
    return json.loads(shown.stdout) if shown.returncode == 0 else None


def data(name):
    return load(DATA / name)


def by_id(library):
    return {e["id"]: e for e in library["exercises"]}
