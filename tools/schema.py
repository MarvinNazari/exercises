#!/usr/bin/env python3
"""Writes exercises.schema.json from tools/lists.py, so its enums can't drift.

    python3 tools/schema.py           # write it
    python3 tools/schema.py --check   # fail if the committed one is out of date

check.py runs the same comparison. The README's field section is the
human-readable spec; the descriptions here say the same in short.
"""

import json
import sys

import library
import lists

ID = "https://wavio.co/exercises/exercises.schema.json"

FIELDS = {
    "id": ({"type": "string", "pattern": lists.ID},
           "The exercise's id, kebab-case. It never changes and is never given to another exercise."),
    "name": ({"type": "string", "minLength": 1},
             "Display name, \"Movement (Equipment)\" in Title Case. May change between releases."),
    "aliases": ({"type": "array", "items": {"type": "string"}},
                "Other names: older names, merged copies' names, common names and abbreviations. May be empty."),
    "category": ({"enum": lists.CATEGORIES},
                 "Body area. full-body is lifts by the legs and upper body together, and carries; cardio is circuit moves and cardio machines; endurance is whole runs, rides, walks "
                 "and swims."),
    "muscles": ({"type": "array", "minItems": 1, "items": {"enum": lists.MUSCLES}},
                "Primary muscles, the one to three the exercise is for."),
    "secondary": ({"type": "array", "items": {"enum": lists.MUSCLES}},
                  "Other muscles that work hard. May be empty."),
    "equipment": ({"type": "array", "minItems": 1, "items": {"enum": lists.EQUIPMENT}},
                  "Every piece of equipment used; bodyweight when nothing else."),
    "variation_group": ({"type": ["string", "null"], "pattern": lists.ID},
                        "Exercises that can stand in for one another share a group id; null for none."),
    "measure": ({"enum": lists.MEASURES}, "What a set records."),
    "per_side": ({"type": "boolean"}, "true when each side counts its own reps, time or distance."),
    "pattern": ({"enum": lists.PATTERNS}, "The movement pattern."),
    "implements": ({"const": 2},
                   "2 when two dumbbells, kettlebells or cable stacks are used at once; a set's weight is then one "
                   "implement's. Left out for one."),
    "level": ({"enum": lists.LEVELS}, "How much practice the exercise needs."),
    "mechanic": ({"enum": lists.MECHANICS},
                 "compound when two or more joints move, isolation when one does. Left out for holds, stretches, "
                 "mobility drills and cardio."),
    "retired": ({"const": True},
                "true for an exercise no longer offered, kept so saved workouts still find it. Left out otherwise."),
    "alternatives": ({"type": "array", "minItems": 1, "maxItems": lists.MAX_ALTERNATIVES, "uniqueItems": True,
                      "items": {"type": "string", "pattern": lists.ID}},
                     "Up to 8 ids of live exercises that can stand in for this one, best first. Left out when none."),
    "how_to": ({"type": "string", "pattern": r"^\*\*Setup\.\*\* "},
               "How the exercise is done, Markdown in three parts: **Setup.**, **Movement.** and **Keep steady.**"),
}


def build():
    """One schema for every format: the root is oneOf, one branch per `format` value. A future
    format is another branch beside format1, under the same $id."""
    properties = {name: {**rule, "description": about} for name, (rule, about) in FIELDS.items()}
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": ID,
        "title": "Exercise list",
        "description": "The exercise list at https://wavio.co/exercises/exercises.json. The file's format field "
                       "decides which branch applies; readers check it before reading and ignore fields they "
                       "don't know.",
        "oneOf": [{"$ref": "#/$defs/format1"}],
        "$defs": {
            "format1": {
                "title": "Format 1",
                "type": "object",
                "required": lists.HEADER,
                "properties": {
                    "format": {"const": 1, "description": "The file's format: 1."},
                    "generated": {"type": "string", "format": "date", "pattern": r"^\d{4}-\d{2}-\d{2}$",
                                  "description": "The release's date (UTC)."},
                    "revision": {"type": "integer", "minimum": 1,
                                 "description": "Orders releases of one day: 1 for a day's first, then 2, 3 and so on."},
                    "licence": {"type": "string", "minLength": 1, "description": "The licence and credits, in one line."},
                    "exercises": {"type": "array", "items": {"$ref": "#/$defs/exercise1"},
                                  "description": "Every exercise, sorted by id, retired ones included."},
                },
            },
            "exercise1": {
                "title": "An exercise, format 1",
                "type": "object",
                "required": lists.REQUIRED,
                "properties": properties,
            },
        },
    }


def text():
    return json.dumps(build(), ensure_ascii=False, indent=2) + "\n"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--check" in argv:
        same = library.SCHEMA.exists() and library.SCHEMA.read_text(encoding="utf-8") == text()
        print("up to date" if same else "out of date: run tools/schema.py")
        return 0 if same else 1
    library.SCHEMA.write_text(text(), encoding="utf-8")
    print(f"wrote {library.SCHEMA.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
