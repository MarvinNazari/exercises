"""check.py: the rules one entry follows, the rules across entries, and the promises against a release."""

import copy
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import check  # noqa: E402
import library  # noqa: E402
import schema  # noqa: E402

GOOD = {
    "id": "bench-press", "name": "Bench Press (Barbell)", "aliases": ["Bench Press", "Flat Bench Press"],
    "category": "chest", "muscles": ["chest"], "secondary": ["shoulders", "triceps"],
    "equipment": ["barbell", "bench"], "variation_group": "flat-press", "measure": "weight_reps", "per_side": False,
    "pattern": "horizontal-push", "level": "intermediate", "mechanic": "compound",
    "how_to": "**Setup.** Lie on a flat bench with your eyes under the bar and your feet flat on the floor. Grip "
              "the bar a little wider than your shoulders and lift it out of the rack so it sits over your "
              "shoulders.\n\n**Movement.** Lower the bar to the middle of your chest, touch it lightly, then press "
              "it back up until your arms are straight.\n\n**Keep steady.** Your shoulder blades pulled back into "
              "the bench, your hips down and your feet planted.",
}


def entry(**changes):
    return {**copy.deepcopy(GOOD), **changes}


def lib(*entries, generated="2026-12-08", revision=1):
    return {"format": 1, "generated": generated, "revision": revision, "licence": "CC BY-SA 4.0",
            "exercises": list(entries)}


class Entry(unittest.TestCase):
    def test_a_good_entry_has_no_problems(self):
        self.assertEqual(check.problems(GOOD), [])

    def test_training_advice_and_cues_are_caught(self):
        for words in ("Squeeze at the top.", "Lower it slowly.", "Breathe out as you press.", "Do 3 sets of 8."):
            how_to = GOOD["how_to"] + " " + words
            self.assertTrue(any(x.startswith("words") for x in check.problems(entry(how_to=how_to))), words)

    def test_a_machine_part_is_not_safety_advice(self):
        self.assertEqual(check.problems(entry(how_to=GOOD["how_to"] + " Release the safety handles.")), [])

    def test_names_follow_the_naming_rule(self):
        self.assertIn('bracket "Freestyle"', check.problems(entry(name="Swim (Freestyle)")))
        self.assertIn("side in the name", check.problems(entry(name="Split Squat Left")))
        self.assertIn("alias is the name: Bench Press (Barbell)s", check.problems(entry(aliases=["Bench Press (Barbell)s"])))

    def test_values_come_from_our_lists(self):
        self.assertIn("muscles", check.problems(entry(muscles=["delts"])))
        self.assertIn("equipment", check.problems(entry(equipment=[])))
        self.assertIn("measure sets", check.problems(entry(measure="sets")))
        self.assertIn("implements is 2 or left out", check.problems(entry(implements=1)))
        self.assertIn("retired is true or left out", check.problems(entry(retired=False)))
        self.assertTrue(check.problems(entry(id="Bench Press")))

    def test_holds_have_no_mechanic(self):
        self.assertIn("a hold, stretch or cardio has no mechanic", check.problems(entry(measure="time")))

    def test_per_side_says_how_sides_go(self):
        self.assertTrue(check.problems(entry(per_side=True)))
        how_to = GOOD["how_to"].replace("arms are straight.", "arms are straight. Do every rep on one side, then switch.")
        self.assertEqual(check.problems(entry(per_side=True, how_to=how_to)), [])

    def test_the_how_to_has_its_three_parts(self):
        self.assertIn("how_to is not Setup / Movement / Keep steady", check.problems(entry(how_to="Lie down and press.")))

    def test_wgers_wording_is_caught(self):
        wger = "Lie on a flat bench with your eyes under the bar and press it."
        self.assertTrue(any("wger" in x for x in check.problems(GOOD, wger)))

    def test_a_missing_field_is_caught(self):
        broken = entry()
        del broken["level"]
        self.assertTrue(any(x.startswith("missing") for x in check.problems(broken)))


class Library(unittest.TestCase):
    def test_a_good_list_is_clean(self):
        other = entry(id="dumbbell-bench-press", name="Bench Press (Dumbbell)", aliases=[])
        self.assertEqual(check.header_problems(lib(GOOD, other)), [])
        self.assertEqual(check.library_problems(lib(GOOD, other)), [])

    def test_a_group_has_two_to_twelve(self):
        self.assertTrue(check.library_problems(lib(GOOD)))

    def test_the_header(self):
        self.assertTrue(check.header_problems({**lib(GOOD), "format": 2}))
        self.assertTrue(check.header_problems(lib(GOOD, revision=0)))
        self.assertTrue(check.header_problems(lib(GOOD, generated="8 Dec")))
        no_licence = lib(GOOD)
        del no_licence["licence"]
        self.assertTrue(check.header_problems(no_licence))

    def test_a_bad_alternative_is_caught(self):
        other = entry(id="dumbbell-bench-press", name="Bench Press (Dumbbell)", aliases=[])
        hold = entry(id="plank", name="Plank", aliases=[], measure="time", mechanic=None, variation_group=None)
        gone = entry(id="old-press", name="Old Press", aliases=[], variation_group=None, retired=True)
        for alternatives, why in ((["bench-press"], "itself"), (["nowhere"], "not in the list"),
                                  (["old-press"], "retired"), (["plank"], "a hold for reps"),
                                  (["dumbbell-bench-press"] * 2, "twice"), ([], "empty")):
            found = check.library_problems(lib(entry(alternatives=alternatives), other, hold, gone))
            self.assertTrue(found, why)
        self.assertEqual(check.library_problems(lib(entry(alternatives=["dumbbell-bench-press"]), other)), [])

    def test_names_and_aliases_are_never_shared(self):
        twin = entry(id="bench-press-2", aliases=[])
        self.assertTrue(check.library_problems(lib(GOOD, twin)))
        alias = entry(id="press", name="Press (Barbell)", aliases=["Bench Press (Barbell)"])
        self.assertTrue(check.library_problems(lib(GOOD, alias)))

    def test_an_id_appears_once(self):
        self.assertTrue(any("appears 2 times" in p for p in check.library_problems(lib(GOOD, GOOD))))


class Release(unittest.TestCase):
    RELEASED = lib(GOOD, entry(id="old-press", name="Old Press", aliases=[], variation_group=None, retired=True),
                   generated="2026-12-08", revision=2)

    def test_the_same_list_passes(self):
        self.assertEqual(check.release_problems(copy.deepcopy(self.RELEASED), self.RELEASED), [])

    def test_no_id_may_go(self):
        now = lib(GOOD, generated="2026-12-09")
        self.assertTrue(any("gone" in p for p in check.release_problems(now, self.RELEASED)))

    def test_retired_never_goes_back_to_false(self):
        now = lib(GOOD, entry(id="old-press", name="Old Press", aliases=[], variation_group=None), generated="2026-12-09")
        self.assertTrue(any("retired" in p for p in check.release_problems(now, self.RELEASED)))

    def test_a_live_entry_may_retire(self):
        now = lib(entry(retired=True), self.RELEASED["exercises"][1], generated="2026-12-09")
        self.assertEqual(check.release_problems(now, self.RELEASED), [])

    def test_never_older_than_the_release(self):
        now = copy.deepcopy(self.RELEASED)
        now["revision"] = 1
        self.assertTrue(check.release_problems(now, self.RELEASED))

    def test_no_release_yet(self):
        self.assertEqual(check.release_problems(lib(GOOD), None), [])


class Committed(unittest.TestCase):
    def test_the_list_is_clean(self):
        self.assertEqual(check.run(library.load(), path=library.FILE), [])

    def test_the_schema_is_up_to_date(self):
        self.assertEqual(library.SCHEMA.read_text(encoding="utf-8"), schema.text())

    def test_the_list_keeps_its_layout(self):
        self.assertEqual(library.dumps(library.load()), library.FILE.read_text(encoding="utf-8"))

    def test_known_alternatives(self):
        e = library.by_id(library.load())
        self.assertIn("lat-pull-down-straight-back", e["pull-ups"]["alternatives"], "a pulldown stands in for a pull-up")
        self.assertIn("pull-ups-on-machine", e["pull-ups"]["alternatives"], "and an easier one")
        self.assertNotIn("facepull", e["lateral-raises"]["alternatives"], "a face pull is no lateral raise")
        self.assertNotIn("kettlebell-swing", e["romanian-deadlift"]["alternatives"], "a swing is no slow hinge")
        self.assertIn("leg-press", e["squats"]["alternatives"])

    def test_the_readme_names_every_allowed_value(self):
        import lists
        readme = (library.ROOT / "README.md").read_text(encoding="utf-8")
        for values in (lists.CATEGORIES, lists.MUSCLES, lists.EQUIPMENT, lists.MEASURES, lists.LEVELS,
                       lists.MECHANICS, lists.PATTERNS):
            for value in values:
                self.assertIn(f"`{value}`", readme, value)

    def test_newest_tag(self):
        self.assertEqual(library.newest(["2026-12-08.2", "2026-12-08.10", "2026-12-07.5", "v1", "x"]), "2026-12-08.10")
        self.assertIsNone(library.newest(["v1"]))


if __name__ == "__main__":
    unittest.main()
