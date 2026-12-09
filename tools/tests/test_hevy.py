"""hevy.py: what a Hevy template row may say, and the file's layout."""

import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import hevy  # noqa: E402

LIB = {"exercises": [
    {"id": "benchpress-dumbbells", "name": "Bench Press (Dumbbell)", "implements": 2},
    {"id": "bench-press", "name": "Bench Press (Barbell)"},
    {"id": "old-press", "name": "Old Press", "retired": True},
]}


def file(**templates):
    return {"format": 1, "source": "Hevy templates", "licence": "CC BY-SA 4.0", "templates": templates}


class Problems(unittest.TestCase):
    def test_a_good_file_is_clean(self):
        good = file(**{
            "79D0BB3A": {"id": "bench-press", "title": "Bench Press (Barbell)"},
            "3601968B": {"id": "benchpress-dumbbells", "title": "Bench Press (Dumbbell)"},
            "0A1B2C3D": {"id": "benchpress-dumbbells", "title": "Bench Press (Kettlebell)", "implements": 1},
        })
        self.assertEqual(hevy.problems(good, LIB), [])

    def test_an_id_must_be_in_the_list_and_live(self):
        found = hevy.problems(file(**{
            "79D0BB3A": {"id": "no-such-id", "title": "A"},
            "3601968B": {"id": "old-press", "title": "B"},
        }), LIB)
        self.assertEqual(len(found), 2)
        self.assertIn("not in exercises.json", found[0] + found[1])
        self.assertIn("retired", found[0] + found[1])

    def test_implements_only_when_it_differs(self):
        found = hevy.problems(file(**{"3601968B": {"id": "benchpress-dumbbells", "title": "A", "implements": 2}}), LIB)
        self.assertEqual(found, ["hevy.json 3601968B: implements 2 is the entry's own; leave it out"])
        found = hevy.problems(file(**{"3601968B": {"id": "bench-press", "title": "A", "implements": 3}}), LIB)
        self.assertEqual(found, ["hevy.json 3601968B: implements is 1 or 2"])

    def test_keys_titles_and_fields(self):
        found = hevy.problems(file(**{
            "abc": {"id": "bench-press", "title": "A"},
            "79D0BB3A": {"id": "bench-press", "title": "A"},
            "3601968B": {"id": "bench-press", "title": "B", "measure": "reps"},
        }), LIB)
        self.assertEqual(len(found), 3)

    def test_header(self):
        found = hevy.problems({"format": 2, "templates": {}}, LIB)
        self.assertEqual(len(found), 4)


class Layout(unittest.TestCase):
    def test_sorted_one_template_per_line_and_stable(self):
        data = file(**{
            "FFFFFFFF": {"id": "bench-press", "title": "Z"},
            "00000000": {"id": "bench-press", "title": "A"},
        })
        text = hevy.dumps(data)
        lines = text.splitlines()
        self.assertTrue(lines[-4].startswith('  "00000000":'))
        self.assertTrue(lines[-3].startswith('  "FFFFFFFF":'))
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "hevy.json"
            path.write_text(text, encoding="utf-8")
            self.assertEqual(hevy.layout_problems(path), [])
            self.assertEqual(hevy.dumps(hevy.load(path)), text)


if __name__ == "__main__":
    unittest.main()
