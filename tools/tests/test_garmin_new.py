"""garmin_new.py: reading Garmin's table, and the record of what was read."""

import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import garmin_new  # noqa: E402
import library  # noqa: E402
import mappings  # noqa: E402

PROFILE = '''
   exerciseCategory: {
       0: "benchPress",
       34: "cardioSensors", // Exercises that use sensors
       65534: "unknown",
       },
   benchPressExerciseName: {
       0: "alternatingPress",
       1: "barbellBenchPress",
       },
   cardioSensorsExerciseName: {
       2: "row", // indoors
       },
   weather: {
       0: "clear",
       },
'''


class Garmin(unittest.TestCase):
    def test_the_table_is_read_by_category_and_exercise(self):
        self.assertEqual(garmin_new.table(PROFILE), {
            "0:0": ("benchPress", "alternatingPress"),
            "0:1": ("benchPress", "barbellBenchPress"),
            "34:2": ("cardioSensors", "row"),
        })

    def test_the_record_keeps_its_keys(self):
        keys = {"10:2", "0:11", "0:2"}
        text = garmin_new.seen_text("About", keys)
        self.assertEqual(garmin_new.seen_keys(json.loads(text)), keys)
        self.assertIn('"0": [2, 11]', text)

    def test_every_matched_exercise_was_read(self):
        matched = set(mappings.load(garmin_new.MAPPING)["exercises"])
        self.assertLessEqual(matched, garmin_new.seen_keys(library.data("garmin-seen.json")))


if __name__ == "__main__":
    unittest.main()
