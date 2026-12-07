"""release.py: the revision, exercises.txt in the site's format, and the changelog."""

import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import release  # noqa: E402

LIB = {
    "format": 1, "generated": "2026-12-08", "revision": 1, "licence": "Licence line.",
    "exercises": [
        {"id": "bench-press", "name": "Bench Press (Barbell)", "category": "chest", "measure": "weight_reps",
         "per_side": False},
        {"id": "dumbbell-row", "name": "Single-Arm Row (Dumbbell)", "category": "back", "measure": "weight_reps",
         "per_side": True},
        {"id": "dumbbell-press", "name": "Bench Press (Dumbbell)", "category": "chest", "measure": "weight_reps",
         "per_side": False, "implements": 2},
        {"id": "both", "name": "Both", "category": "legs", "measure": "reps", "per_side": True, "implements": 2},
        {"id": "old-press", "name": "Old Press (Barbell)", "category": "chest", "measure": "weight_reps",
         "per_side": False, "retired": True},
        {"id": "run", "name": "Run", "category": "endurance", "measure": "distance_time", "per_side": False},
    ],
}


class Revision(unittest.TestCase):
    def test_a_new_day_starts_at_one(self):
        self.assertEqual(release.stamp({"generated": "2026-12-07", "revision": 4}, "2026-12-08"), ("2026-12-08", 1))
        self.assertEqual(release.stamp(None, "2026-12-08"), ("2026-12-08", 1))

    def test_the_same_day_counts_up(self):
        self.assertEqual(release.stamp({"generated": "2026-12-08", "revision": 2}, "2026-12-08"), ("2026-12-08", 3))

    def test_a_release_from_the_future_stops(self):
        with self.assertRaises(SystemExit):
            release.stamp({"generated": "2026-12-09", "revision": 1}, "2026-12-08")


class Text(unittest.TestCase):
    def test_one_per_line_without_endurance_or_retired(self):
        # The site's exercises.txt layout; endurance and retired entries left out.
        expected = "\n".join([
            "# Exercise list, 2026-12-08: 4 exercises.",
            "# Strength workouts that name these ids: https://wavio.co/cadence/strength-format/",
            "# Tab-separated: id, name, category, measure, and per_side or implements=2 where they apply.",
            "# Licence line.",
            "# Full entries (how-tos, muscles, equipment, alternatives): https://wavio.co/exercises/exercises.json",
            "bench-press\tBench Press (Barbell)\tchest\tweight_reps\t",
            "dumbbell-row\tSingle-Arm Row (Dumbbell)\tback\tweight_reps\tper_side",
            "dumbbell-press\tBench Press (Dumbbell)\tchest\tweight_reps\timplements=2",
            "both\tBoth\tlegs\treps\tper_side implements=2",
        ]) + "\n"
        self.assertEqual(release.txt(LIB), expected)


class Changelog(unittest.TestCase):
    def test_changes(self):
        new = copy.deepcopy(LIB)
        new["exercises"][0]["name"] = "Flat Bench Press (Barbell)"
        new["exercises"][1]["measure"] = "reps"
        new["exercises"][2]["retired"] = True
        new["exercises"][4]["how_to"] = "**Setup.** Changed."
        new["exercises"].append({"id": "squat", "name": "Squat (Barbell)", "category": "legs", "measure": "weight_reps"})
        lines = release.changes(LIB, new)
        self.assertEqual(lines, [
            "- Added: `squat` (Squat (Barbell)).",
            "- Retired: `dumbbell-press` (Bench Press (Dumbbell)).",
            "- Renamed: `bench-press` from Bench Press (Barbell) to Flat Bench Press (Barbell).",
            "- Changed `dumbbell-row`: measure weight_reps to reps.",
            "- Edited 1 other entry (how-to, muscles, aliases, alternatives or other fields).",
        ])
        self.assertEqual(release.changes(LIB, copy.deepcopy(LIB)), [])

    def test_unreleased_notes_become_the_entry(self):
        text = "# Changelog\n\nIntro.\n\n## Unreleased\n\n- A note.\n\n## 2026-12-07.1\n\n- Old.\n"
        out = release.changelog(text, "2026-12-08.1", ["- Added: `squat`."])
        self.assertEqual(out, "# Changelog\n\nIntro.\n\n## 2026-12-08.1\n\n- A note.\n- Added: `squat`.\n\n"
                              "## 2026-12-07.1\n\n- Old.\n")

    def test_no_unreleased_notes(self):
        text = "# Changelog\n\nIntro.\n\n## 2026-12-07.1\n\n- Old.\n"
        out = release.changelog(text, "2026-12-08.1", ["- Added: `squat`."])
        self.assertEqual(out, "# Changelog\n\nIntro.\n\n## 2026-12-08.1\n\n- Added: `squat`.\n\n## 2026-12-07.1\n\n- Old.\n")


if __name__ == "__main__":
    unittest.main()
