"""mappings.py: what a mapping row may say, and the file's layout."""

import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import mappings  # noqa: E402

LIB = {"exercises": [
    {"id": "benchpress-dumbbells", "name": "Bench Press (Dumbbell)", "implements": 2},
    {"id": "bench-press", "name": "Bench Press (Barbell)"},
    {"id": "old-press", "name": "Old Press", "retired": True},
]}


def file(**rows):
    return {"format": 1, "source": "An app's exercises", "licence": "CC BY-SA 4.0", "exercises": rows}


class Problems(unittest.TestCase):
    def test_a_good_file_is_clean(self):
        good = file(**{
            "79D0BB3A": {"id": "bench-press"},
            "3601968B": {"id": "benchpress-dumbbells"},
        })
        self.assertEqual(mappings.problems(good, LIB), [])

    def test_an_id_must_be_in_the_list_and_live(self):
        found = mappings.problems(file(**{
            "79D0BB3A": {"id": "no-such-id"},
            "3601968B": {"id": "old-press"},
        }), LIB)
        self.assertEqual(len(found), 2)
        self.assertIn("not in exercises.json", found[0] + found[1])
        self.assertIn("retired", found[0] + found[1])

    def test_a_row_is_only_an_id(self):
        found = mappings.problems(file(**{"3601968B": {"id": "benchpress-dumbbells", "implements": 1}}), LIB)
        self.assertEqual(found, ["mapping 3601968B: a row has an id and nothing else"])

    def test_keys(self):
        found = mappings.problems(file(**{" abc": {"id": "bench-press"}, "": {"id": "bench-press"}}), LIB)
        self.assertEqual(len(found), 2)

    def test_header(self):
        found = mappings.problems({"format": 2, "exercises": {}}, LIB)
        self.assertEqual(len(found), 4)


class Layout(unittest.TestCase):
    def test_sorted_one_row_per_line_and_stable(self):
        data = file(**{"FFFFFFFF": {"id": "bench-press"}, "00000000": {"id": "bench-press"}})
        text = mappings.dumps(data)
        lines = text.splitlines()
        self.assertTrue(lines[-4].startswith('  "00000000":'))
        self.assertTrue(lines[-3].startswith('  "FFFFFFFF":'))
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "app.json"
            path.write_text(text, encoding="utf-8")
            self.assertEqual(mappings.layout_problems(path), [])
            self.assertEqual(mappings.all_problems(LIB, folder), [])
            self.assertEqual(mappings.dumps(mappings.load(path)), text)


if __name__ == "__main__":
    unittest.main()
