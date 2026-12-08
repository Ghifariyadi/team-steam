"""
Settings for the reproducible notebooks.

The ONE switch (use our saved results, or call Gemini again) is in the first cell of
02_scale_up.ipynb. 02 saves the choice in export_reproducible/mode.json, and 01, 03 and 04
read it from there. 05 has its own switch for Sensemaker (RERUN_SENSEMAKER) and does not follow it. If nobody has chosen yet, the default is: use our saved
results, no API key, nothing in ../../data is changed.

This file only holds the things you rarely change (games, human label files, model).
Every notebook starts with: from settings import *
"""
import os
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent

# ---------------------------------------------------------------------------
# 1. The switch (set in 02_scale_up.ipynb, not here). These are only the defaults.
#    RERUN_GEMINI False = reuse what we saved in ../../data (free, no API key)
#                  True  = call Gemini again (key in ../../.env, costs money,
#                          new files go to ./export_reproducible)
#    LABEL_LIMIT   only for RERUN_GEMINI = True. How many reviews to label (None = all)
#    DATA_SOURCE   "current" = our data, "kaggle" = download again, "own" = your csv
#    OWN_CSV       your csv when DATA_SOURCE = "own"
RERUN_GEMINI = False
LABEL_LIMIT = None
DATA_SOURCE = "current"
OWN_CSV = HERE / "my_reviews.csv"

# ---------------------------------------------------------------------------
# 2. The games to keep. Use None to keep every game in the file.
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
MODE_FILE = DATA_OUT / "mode.json"   # the choice made in 02 (this folder is not in git)
READ_DIR = DATA_IN                   # where the earlier steps' results are read from
MODE_FROM = "default"                # "02" once a choice has been saved


def _check(rerun_gemini, data_source):
    if data_source not in ("current", "kaggle", "own"):
        raise ValueError('DATA_SOURCE has to be "current", "kaggle" or "own".')
    if data_source == "own" and not rerun_gemini:
        raise ValueError('DATA_SOURCE = "own" needs RERUN_GEMINI = True (we have no saved labels for your data).')


def _apply(rerun_gemini, label_limit, data_source, own_csv):
    global RERUN_GEMINI, LABEL_LIMIT, DATA_SOURCE, OWN_CSV, READ_DIR
    _check(rerun_gemini, data_source)
    RERUN_GEMINI = bool(rerun_gemini)
    LABEL_LIMIT = label_limit
    DATA_SOURCE = data_source
    OWN_CSV = HERE / own_csv      # a full path also works
    READ_DIR = DATA_OUT if RERUN_GEMINI else DATA_IN
    if RERUN_GEMINI:
        DATA_OUT.mkdir(exist_ok=True)


def choose(rerun_gemini=False, label_limit=None, data_source="current", own_csv="my_reviews.csv"):
    """Called by the first cell of 02_scale_up.ipynb. Applies the choice and saves it for 01, 03, 04, 05."""
    global MODE_FROM
    _apply(rerun_gemini, label_limit, data_source, own_csv)
    DATA_OUT.mkdir(exist_ok=True)
    with open(MODE_FILE, "w") as f:
        json.dump({"rerun_gemini": bool(rerun_gemini), "label_limit": label_limit,
                   "data_source": data_source, "own_csv": str(own_csv)}, f, indent=1)
    MODE_FROM = "02"


# read the choice from 02, if there is one
if MODE_FILE.exists():
    try:
        _m = json.load(open(MODE_FILE))
        _apply(_m["rerun_gemini"], _m["label_limit"], _m["data_source"], _m["own_csv"])
        MODE_FROM = "02"
    except Exception as e:
        print("Could not read export_reproducible/mode.json, using the defaults.", e)


def print_mode():
    if RERUN_GEMINI:
        print(f"Mode: calling Gemini again ({GEMINI_MODEL}). New files go to {DATA_OUT}")
    else:
        print("Mode: reusing our saved results. No Gemini calls, nothing is written to ../../data")
    print(f"Data: {DATA_SOURCE}")
    if MODE_FROM == "02":
        print("(this is the choice from the first cell of 02_scale_up.ipynb)")
    else:
        print("(default. To change it, edit the first cell of 02_scale_up.ipynb and run that notebook)")
