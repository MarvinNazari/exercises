"""The allowed values of an entry's fields, in one place.

check.py, schema.py and the README's field section all follow these lists.
Adding a value is a change to the list's format promise only when a reader
could not ignore it; see README.md.
"""

FORMAT = 1

CATEGORIES = ["arms", "legs", "abs", "chest", "back", "shoulders", "calves", "full-body", "cardio", "endurance"]

MUSCLES = ["biceps", "triceps", "forearms", "shoulders", "chest", "lats", "traps", "lower-back", "abs", "obliques",
           "glutes", "quads", "hamstrings", "adductors", "abductors", "hip-flexors", "calves", "neck", "brachialis",
           "serratus", "soleus", "tibialis"]

EQUIPMENT = ["barbell", "dumbbell", "kettlebell", "cable", "machine", "smith-machine", "trap-bar", "ez-bar",
             "bench", "incline-bench", "pull-up-bar", "resistance-band", "swiss-ball", "gym-mat", "plate",
             "landmine", "suspension-trainer", "bodyweight", "medicine-ball", "plyo-box", "ab-wheel", "jump-rope",
             "battle-rope", "sled", "foam-roller", "dip-station", "roman-chair", "rings", "hangboard", "sandbag",
             "tire", "sledgehammer"]

MEASURES = ["weight_reps", "assisted_reps", "weighted_reps", "reps", "time", "weight_time", "distance_time",
            "weight_distance"]

LEVELS = ["beginner", "intermediate", "advanced"]

MECHANICS = ["compound", "isolation"]

PATTERNS = ["vertical-pull", "horizontal-pull", "horizontal-push", "vertical-push", "dip", "squat", "lunge", "hinge",
            "chest-fly", "shoulder-raise", "shoulder-extension", "rotator-cuff", "scapular", "elbow-flexion",
            "elbow-extension", "wrist", "grip", "knee-extension", "knee-flexion", "hip-abduction", "hip-adduction",
            "hip-extension", "calf", "tibialis", "core-flexion", "core-rotation", "core-stability", "carry", "olympic",
            "jump", "conditioning", "cardio", "endurance", "skill", "stretch", "mobility", "neck", "deep-core"]

# The bracket at the end of a name: what carries the load.
BRACKETS = ["Barbell", "Dumbbell", "Kettlebell", "DB/KB", "Cable", "Machine", "Smith Machine", "Trap Bar", "EZ Bar",
            "Band", "Landmine", "Plate", "Suspension Trainer", "Medicine Ball", "Rings", "Sandbag"]

# How a set is counted: an alternative is counted the same way (a hold never stands in for reps).
COUNTED = {"weight_reps": "reps", "assisted_reps": "reps", "weighted_reps": "reps", "reps": "reps", "time": "time",
           "weight_time": "time", "distance_time": "distance", "weight_distance": "distance"}

# Measures with no mechanic: holds, stretches and cardio.
NO_MECHANIC = {"time", "weight_time", "distance_time"}

HEADER = ["format", "generated", "revision", "licence", "exercises"]

# An entry's fields in the order the file writes them. Fields not listed here go after, as they come.
ORDER = ["id", "name", "aliases", "category", "muscles", "secondary", "equipment", "variation_group", "measure",
         "per_side", "pattern", "implements", "level", "mechanic", "retired", "alternatives", "how_to"]

# Fields every entry has.
REQUIRED = ["id", "name", "aliases", "category", "muscles", "secondary", "equipment", "variation_group", "measure",
            "per_side", "pattern", "level", "how_to"]

MAX_ALTERNATIVES = 8
GROUP_SIZE = (2, 12)
ID = r"^[a-z0-9]+(-[a-z0-9]+)*$"
