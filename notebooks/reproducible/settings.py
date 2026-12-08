"""
Settings for the reproducible notebooks.
Change things here, not inside the notebooks. Every notebook starts with: from settings import *

By default nothing is sent to Gemini and nothing in ../../data is changed. You can press
Run All on all five notebooks, in order, with no API key.
"""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent

# ---------------------------------------------------------------------------
# 1. Reuse our saved Gemini results, or call Gemini again?
#    False = reuse what we saved in ../../data (free, no API key, takes a few minutes)
#    True  = call Gemini again. Needs a key in ../../.env and costs money.
#            New files go to ./export_reproducible, our files in ../../data stay untouched.
RERUN_GEMINI = False

# only used when RERUN_GEMINI = True. How many reviews to label in 02_scale_up
# (None = all of them). Try 50 first, a full run took us about 46 minutes.
LABEL_LIMIT = None

# ---------------------------------------------------------------------------
# 2. Where the reviews come from
#    "current" = our data (Kaggle Steam reviews, 3 games), rebuilt from our saved file
#    "kaggle"  = download the Kaggle file again (needs internet, see README)
#    "own"     = your own csv, set OWN_CSV below. Then RERUN_GEMINI has to be True,
#                because there are no saved Gemini labels for your data.
DATA_SOURCE = "current"

# change this to your csv when DATA_SOURCE = "own"
# needed columns: game, review, recommendation ("Recommended" / "Not recommended")
# optional column: language
OWN_CSV = HERE / "my_reviews.csv"

# the games to keep. Use None to keep every game in the file.
GAMES = [
    "Counter-Strike 2",
    "PUBG: BATTLEGROUNDS",
    "Grand Theft Auto V",
]

# ---------------------------------------------------------------------------
# 3. Human labels (kappa test and the 10-review trial)
#    Two sets of labels on the same 90 reviews. One set is from two annotators who
#    labeled together, the other from a third annotator who labeled on their own.
#    Needed columns: case_id, toxicity_clean, irony_clean (yes / no / uncertain)
HUMAN_LABELS_1 = REPO / "data" / "blind_labelling_annotator_1.csv"
HUMAN_LABELS_2 = REPO / "data" / "blind_labelling_annotator_2.csv"

# ---------------------------------------------------------------------------
# 4. Model
GEMINI_MODEL = "gemini-3.5-flash-lite"
TEMPERATURE = 0
MODEL_TAG = GEMINI_MODEL.replace("/", "_")

# ---------------------------------------------------------------------------
# folders (no need to touch these)
DATA_IN = REPO / "data"        # our files. We only read from here.
DATA_OUT = HERE / "export_reproducible"    # everything new is written here, never in ../../data
PROMPTS = REPO / "prompts"
SCRIPTS = REPO / "scripts"
READ_DIR = DATA_OUT if RERUN_GEMINI else DATA_IN   # where the earlier steps' results are read from

if RERUN_GEMINI:
    DATA_OUT.mkdir(exist_ok=True)

if DATA_SOURCE == "own" and not RERUN_GEMINI:
    raise ValueError('DATA_SOURCE = "own" needs RERUN_GEMINI = True (we have no saved labels for your data).')


def print_mode():
    if RERUN_GEMINI:
        print(f"Mode: calling Gemini again ({GEMINI_MODEL}). New files go to {DATA_OUT}")
    else:
        print("Mode: reusing our saved results. No Gemini calls, nothing is written to ../../data")
    print(f"Data: {DATA_SOURCE}")
