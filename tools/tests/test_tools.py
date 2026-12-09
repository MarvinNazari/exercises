"""alternatives.py, merge.py and wger_new.py."""

import copy
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import alternatives  # noqa: E402
import library  # noqa: E402
import merge  # noqa: E402
import wger_new  # noqa: E402

SAMPLE = ["deadlifts", "chin-tuck", "romanian-deadlift", "lateral-raises", "leg-press", "benchpress-dumbbells",
          "plank", "lat-pull-down-straight-back", "trap-bar-deadlift", "kettlebell-swing", "facepull",
          "dumbbell-hip-thrust", "1-arm-half-kneeling-lat-pulldown", "dumbbell-goblet-squat", "step-down",
          "copenhagen-dip", "cable-tibialis-raise", "burpees", "bulgarian-split-squat", "seated-hip-adduction"]


class Alternatives(unittest.TestCase):
    def test_the_ranking_gives_the_stored_lists(self):
        lib = library.load()
        entries = library.by_id(lib)
        sample = [i for i in SAMPLE if i in entries]
        self.assertGreaterEqual(len(sample), 15)
        for i, found in alternatives.ranked(lib, sample).items():
            self.assertEqual(found, entries[i].get("alternatives", []), i)

    def test_every_live_entry_not_set_by_hand(self):
        lib = library.load()
        entries = library.by_id(lib)
        hand = set(library.data("common.json")["hand_set"])
        live = [e["id"] for e in lib["exercises"] if not e.get("retired") and e["id"] not in hand]
        differ = [i for i, found in alternatives.ranked(lib, live).items() if found != entries[i].get("alternatives", [])]
        self.assertEqual(differ, [])

    def test_write_touches_only_the_named_entries(self):
        lib = library.load()
        before = copy.deepcopy(lib)
        alternatives.write(lib, {"squats": ["leg-press"]})
        changed = [a["id"] for a, b in zip(before["exercises"], lib["exercises"]) if a != b]
        self.assertEqual(changed, ["squats"])


    def test_retire_takes_it_out_of_every_list(self):
        lib = library.load()
        naming = alternatives.retire(lib, ["trap-bar-deadlift"])
        self.assertIn("deadlifts", naming)
        entries = library.by_id(lib)
        self.assertTrue(entries["trap-bar-deadlift"]["retired"])
        self.assertFalse([e["id"] for e in lib["exercises"] if "trap-bar-deadlift" in e.get("alternatives", [])])


class Merge(unittest.TestCase):
    def new_entry(self):
        squat = copy.deepcopy(library.by_id(library.load())["squats"])
        squat.pop("alternatives")
        return {**squat, "id": "test-squat", "name": "Test Squat (Barbell)", "aliases": [], "wger": 99999,
                "flag": "a note"}

    def test_a_new_entry_is_ranked_and_recorded(self):
        lib, table = library.load(), library.data("wger-ids.json")
        new, replaced = merge.merge(lib, [self.new_entry()], table)
        self.assertEqual((new, replaced), (["test-squat"], []))
        merged = library.by_id(lib)["test-squat"]
        self.assertNotIn("flag", merged)
        self.assertNotIn("wger", merged)
        self.assertIn("leg-press", merged["alternatives"])
        self.assertEqual(table["wger"]["99999"], "test-squat")

    def test_a_replaced_entry_keeps_retired_and_its_alternatives(self):
        lib, table = library.load(), library.data("wger-ids.json")
        retired = next(e for e in lib["exercises"] if e.get("retired"))
        edit = {k: v for k, v in retired.items() if k not in ("retired", "alternatives")}
        merge.merge(lib, [edit], table)
        after = library.by_id(lib)[retired["id"]]
        self.assertTrue(after["retired"])
        self.assertEqual(after.get("alternatives"), retired.get("alternatives"))

    def test_the_wger_table_keeps_its_layout(self):
        path = library.DATA / "wger-ids.json"
        self.assertEqual(merge.wger_ids_text(json.loads(path.read_text(encoding="utf-8"))), path.read_text(encoding="utf-8"))


class WgerNew(unittest.TestCase):
    def test_a_name_as_an_id(self):
        self.assertEqual(wger_new.slug("Bench Press"), "bench-press")
        self.assertEqual(wger_new.slug("Dumbbell farmer's carry"), "dumbbell-farmers-carry")
        self.assertEqual(wger_new.slug("Développé couché"), "developpe-couche")
        self.assertEqual(wger_new.slug("Rock & Roll"), "rock-and-roll")

    def test_a_taken_name_gets_its_equipment_then_category_then_a_number(self):
        taken = {"bench-press"}
        found = []
        for _ in range(3):
            found.append(wger_new.propose_id("Bench Press", ["dumbbell"], "chest", taken))
            taken.add(found[-1])
        found.append(wger_new.propose_id("Bench Press", [], None, taken))
        self.assertEqual(found, ["bench-press-dumbbell", "bench-press-chest", "bench-press-2", "bench-press-3"])

    def test_every_id_ever_given_is_taken(self):
        taken = wger_new.taken_ids()
        self.assertIn("split-squats-left", taken, "renamed before the first release")
        self.assertIn("2-handed-kettlebell-swing", taken, "merged before the first release")
        self.assertIn("kettlebell-thruster", taken, "retired")

    def test_report(self):
        table = {"wger": {"1": "bench-press", "2": "gone-one"}, "removed": {"3": "junk"}, "groups": {"g": "flat-press"}, "renamed": {}}
        fetched = {"1": {"name": "Bench Press"}, "3": {"name": "Junk"},
                   "4": {"name": "Bench Press", "aliases": [], "category": "chest", "muscles": ["chest"],
                         "secondary": [], "equipment": ["dumbbell"], "variation_group": "g"}}
        new, lines = wger_new.report(fetched, {"1": {"name": "Barbell Bench Press"}}, table, {"bench-press"})
        self.assertEqual(new, ["4"])
        self.assertTrue(lines[0].startswith("+ wger 4 'Bench Press' -> bench-press-dumbbell"))
        self.assertTrue(lines[0].endswith("group flat-press"))
        self.assertTrue(lines[1].startswith("- wger 2 is gone"))
        self.assertTrue(lines[2].startswith("~ wger 1 renamed there"))

    def test_names_match_across_lists(self):
        self.assertEqual(wger_new.name_key("Pullups")[0], wger_new.name_key("Pull-Up")[0])
        self.assertEqual(wger_new.name_key("Barbell Bench Press")[1], wger_new.name_key("Bench Press (Barbell)")[1])
        self.assertEqual(wger_new.name_key("Side Lateral Raise", "dumbbell"), wger_new.name_key("Lateral Raise (Dumbbell)"))
        self.assertNotEqual(wger_new.name_key("Chin-Up")[0], wger_new.name_key("Pull-Up")[0])


if __name__ == "__main__":
    unittest.main()
