#!/usr/bin/env python3
"""Releases exercises.json: stamps it, writes exercises.txt and the changelog, commits and tags.

    python3 tools/release.py --dry-run   # show the release; writes only .build/exercises.txt
    python3 tools/release.py             # release on a clean tree; prints the push command

A release:

1. starts from the latest release tag's exercises.json (before the first tag,
   the last commit's), and stops when nothing changed and CHANGELOG.md has no
   "Unreleased" notes;
2. stamps `generated` (today, UTC) and `revision` (1 on a new day, else the
   last release's plus 1), so readers see it as newer;
3. runs every check of tools/check.py, against the last release too;
4. writes exercises.txt (one exercise per line, endurance and retired left out);
5. turns CHANGELOG.md's "Unreleased" notes into the release's entry, with
   the ids added, retired and renamed and the facts changed (measure,
   per_side, implements);
6. commits "Release <date>.<revision>" and tags it `<date>.<revision>`.

It never pushes.
"""

import argparse
import datetime
import sys

import check
import hevy
import library
import lists

FACTS = ("measure", "per_side", "implements")
TXT_HEADER = [
    "# Exercise list, {generated}: {count} exercises.",
    "# Strength workouts that name these ids: https://wavio.co/cadence/strength-format/",
    "# Tab-separated: id, name, category, measure, and per_side or implements=2 where they apply.",
    "# {licence}",
    "# Full entries (how-tos, muscles, equipment, alternatives): https://wavio.co/exercises/exercises.json",
]


def today():
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


def stamp(previous, day):
    """(generated, revision) for a release on `day` after `previous` (a header, or None)."""
    if previous is None or previous["generated"] < day:
        return day, 1
    if previous["generated"] == day:
        return day, previous["revision"] + 1
    sys.exit(f"the last release is dated {previous['generated']}, after today ({day})")


def txt(lib):
    """exercises.txt: the list one per line, endurance and retired left out."""
    exercises = [e for e in lib["exercises"] if e.get("category") != "endurance" and not e.get("retired")]
    lines = []
    for e in exercises:
        flags = " ".join(f for f in ("per_side" if e.get("per_side") else None,
                                      f"implements={e['implements']}" if e.get("implements", 1) > 1 else None) if f)
        lines.append("\t".join([e["id"], e["name"], e.get("category") or "", e["measure"], flags]))
    header = [line.format(generated=lib["generated"], count=len(exercises), licence=lib["licence"]) for line in TXT_HEADER]
    return "\n".join(header + lines) + "\n"


def changes(old, new):
    """The release's computed lines, against the previous file."""
    before, after = library.by_id(old), library.by_id(new)
    added = sorted(after.keys() - before.keys())
    retired = sorted(i for i in after if after[i].get("retired") and not before.get(i, {}).get("retired"))
    renamed = sorted(i for i in after.keys() & before.keys() if after[i]["name"] != before[i]["name"])
    facts = sorted(i for i in after.keys() & before.keys()
                   if any(after[i].get(k) != before[i].get(k) for k in FACTS))
    listed = set(added) | set(retired) | set(renamed) | set(facts)
    other = sorted(i for i in after.keys() & before.keys() if i not in listed and after[i] != before[i])
    lines = []
    if added:
        lines.append("Added: " + ", ".join(f"`{i}` ({after[i]['name']})" for i in added) + ".")
    if retired:
        lines.append("Retired: " + ", ".join(f"`{i}` ({after[i]['name']})" for i in retired) + ".")
    if renamed:
        lines.append("Renamed: " + ", ".join(f"`{i}` from {before[i]['name']} to {after[i]['name']}" for i in renamed) + ".")
    for i in facts:
        said = []
        for k in FACTS:
            a, b = before[i].get(k), after[i].get(k)
            if a != b:
                said.append(f"{k} {a if a is not None else 'left out'} to {b if b is not None else 'left out'}")
        lines.append(f"Changed `{i}`: " + ", ".join(said) + ".")
    if other:
        lines.append(f"Edited {len(other)} other {'entry' if len(other) == 1 else 'entries'} "
                     "(how-to, muscles, aliases, alternatives or other fields).")
    if old.get("licence") != new.get("licence"):
        lines.append(f"Licence line now reads: {new['licence']}")
    return [f"- {line}" for line in lines]


def split_changelog(text):
    """(intro, Unreleased notes or None, the earlier entries)."""
    start = text.find("\n## ")
    if start < 0:
        return text.rstrip("\n") + "\n", None, ""
    intro, rest = text[:start + 1], text[start + 1:]
    if not rest.startswith("## Unreleased"):
        return intro, None, rest
    end = rest.find("\n## ", 1)
    body = rest[len("## Unreleased"):end + 1 if end >= 0 else len(rest)].strip("\n")
    return intro, body or None, rest[end + 1:] if end >= 0 else ""


def changelog(text, version, computed):
    intro, notes, earlier = split_changelog(text)
    body = "\n".join(part for part in (notes, "\n".join(computed)) if part)
    return intro + f"## {version}\n\n{body}\n" + ("\n" + earlier if earlier else "")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    tag = library.latest_tag()
    previous = library.at(tag) if tag else library.at("HEAD")
    lib = library.load()
    text = library.CHANGELOG.read_text(encoding="utf-8")
    _, notes, _ = split_changelog(text)
    computed = changes(previous, lib) if previous else []
    if previous and not computed and not notes:
        sys.exit("nothing to release: exercises.json is as released and CHANGELOG.md has no Unreleased notes")
    if not args.dry_run and library.git("status", "--porcelain").stdout.strip():
        sys.exit("commit or stash your changes first: a release commits only its own")
    lib["generated"], lib["revision"] = stamp(previous, today())
    version = f"{lib['generated']}.{lib['revision']}"
    found = check.run(lib, library.at(tag) if tag else None) + check.schema_problems(lib)
    if hevy.FILE.exists():
        found += hevy.problems(hevy.load(), lib)
    if found:
        sys.exit("not released:\n" + "\n".join(found))
    entry = changelog(text, version, computed)
    if args.dry_run:
        library.BUILD.mkdir(exist_ok=True)
        (library.BUILD / "exercises.txt").write_text(txt(lib), encoding="utf-8")
        print(f"would release {version}" + (f" after {tag}" if tag else " (the first release tag)"))
        print(entry[len(split_changelog(text)[0]):].split("\n## ", 1)[0])
        print("exercises.txt written to .build/exercises.txt; nothing else written")
        return 0
    library.save(lib)
    library.TXT.write_text(txt(lib), encoding="utf-8")
    library.CHANGELOG.write_text(entry, encoding="utf-8")
    library.git("add", "exercises.json", "exercises.txt", "CHANGELOG.md")
    library.git("commit", "-q", "-m", f"Release {version}")
    library.git("tag", "-a", version, "-m", f"Release {version}")
    print(f"released {version}. Publish it with:\n  git push origin main {version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
