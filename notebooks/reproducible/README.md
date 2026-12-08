# Reproducible notebooks

This folder lets anyone run our analysis again without touching our own notebooks or our data. The notebooks here are tidier copies of the ones in `notebooks/`, in the same order we used them, with a few changes so that **Run All** works. They are neater to read than our originals, which are the ones that produced the numbers.

Our files in `data/` are only read, never written. Everything new goes to `export_reproducible/` (it is created when needed and is not committed to GitHub). It also holds `mode.json`, the small file where 02 remembers your choice.

**If a notebook or pipeline fails,** let Muhammad Ghifariyadi know: ghifariyadi@berkeley.edu or ghifariyadi.muhammad@gmail.com.

## What each notebook is for

Each notebook answers one question. They run in order because each one uses the result of the one before (01 stands alone).

| Notebook | The question it answers | What you should see | On the website? |
|---|---|---|---|
| `01_kappa_test` | Can we trust the human labels? Do the two sets of human labels agree? | Cohen's kappa: toxicity 0.845, irony 0.903 | Yes, the agreement slide |
| `02_scale_up` | What does Gemini label for every review (first pass), and does it match the humans on a 10-review trial? | 7,363 reviews labeled, 47.5% flagged toxic | Yes, the 47.5% |
| `03_harm_recheck` | Is 47.5% too high? A review that only complains about cheating should not count as toxic. We ask Gemini again about the flagged ones with that one extra rule | 47.5% drops to 22.7% (1,669 reviews). Also rebuilds the master table | Yes, the main result |
| `04_toxic_evidence` | Why is each toxic review toxic? Gemini points at the exact words, their type (insult, identity attack, threat, ...) and who they are aimed at | 94% of toxic reviews have a quote that really is in the review. Insult at a person is the most common type (49%) | No. It checks and describes the labels |
| `05_sensemaker_topics` | What kinds of toxicity show up? Google's Sensemaker groups the toxic reviews into topics | 4 main topics plus "Other" (34 / 26 / 24 / 13 / 3 on 100 reviews) | Yes, the topics slide |

Where each one reads from: 02 uses the review list and the human labels. 03 uses the labels from 02. 04 uses the result of 03. 05 uses the result of 03, and 04 only for the comparison table in its section 6.

## Quick start

```bash
uv sync --frozen
```

Pick the `.venv` environment as the notebook kernel (VS Code: top right of the notebook). Then open the notebooks and press **Run All**, one by one, in this order:

| Notebook | What it does |
|---|---|
| `01_kappa_test.ipynb` | Cohen's kappa between the two sets of human labels on the 90-review pilot |
| `02_scale_up.ipynb` | Loads the reviews, tests Gemini on 10 reviews, labels every review (first pass) |
| `03_harm_recheck.ipynb` | Re-checks the toxic ones with the cheating rule. Also rebuilds the master table |
| `04_toxic_evidence.ipynb` | Finds the exact toxic phrases, their type and who they are aimed at |
| `05_sensemaker_topics.ipynb` | Groups the toxic reviews into topics with Google's Sensemaker |

To call Gemini again (see the switch below) you also need `python-dotenv`, which is not in `uv.lock`:

```bash
uv pip install python-dotenv
```

**How long it takes.** Saved results (default): a few minutes for all five. Calling Gemini again: about 1 hour in our run (`02` 42 min for 7,365 reviews, `03` 14 min for 3,520, `04` 4 min for 1,662, `01` seconds). The Sensemaker re-run in `05` did not succeed in our test because of API quota (see below); Sensemaker did work in our original project run. Times depend on Gemini's rate limits.

By default the notebooks **do not call Gemini**. They read our saved results from `data/` and rebuild the same tables, so you need no API key and it takes a few minutes. The numbers should match the website.

## The switch: saved results or run Gemini again

The choice is made **once, in the first code cell of `02_scale_up.ipynb`**. Change it there, run 02, and notebooks 01, 03 and 04 follow your choice. `05` does not: Sensemaker has its own switch inside `05` (`RERUN_SENSEMAKER`, off by default). (02 saves it in `export_reproducible/mode.json`; each notebook prints which mode it is in. If you have not chosen yet, the default is to use our saved results.)

| Setting (first cell of 02) | Default | What it does |
|---|---|---|
| `RERUN_GEMINI` | `False` | `False` = use our saved Gemini results. `True` = call Gemini again (needs a key, costs money) |
| `LABEL_LIMIT` | `None` | Only with `RERUN_GEMINI = True`. How many reviews 02 labels. Try `50` first |
| `DATA_SOURCE` | `"current"` | `"current"` = our data, `"kaggle"` = download the Kaggle file again, `"own"` = your own csv |
| `OWN_CSV` | `my_reviews.csv` | Your csv, only used when `DATA_SOURCE = "own"` |

The things you rarely change are in `settings.py`:

| Setting | Default | What it does |
|---|---|---|
| `GAMES` | our 3 games | Which games to keep. `None` keeps every game in the file |
| `HUMAN_LABELS_1`, `HUMAN_LABELS_2` | our two files | The human labels for the kappa test |
| `GEMINI_MODEL`, `TEMPERATURE` | `gemini-3.5-flash-lite`, `0` | Model settings |

## Using your own data

1. Make a csv with the columns `game`, `review` and `recommendation` (`Recommended` or `Not recommended`). A `language` column is optional.
2. In the first cell of `02_scale_up.ipynb` set `DATA_SOURCE = "own"`, `OWN_CSV = "path/to/your.csv"` and `RERUN_GEMINI = True`. In `settings.py` set `GAMES = None` (or your game names).
   `RERUN_GEMINI` has to be `True` because we have no saved labels for your data.
3. Copy `.env.example` to `.env` in the repo root and add `GEMINI_API_KEY`.
4. Run 02 to 05 in order (run 02 first, so 03 and 04 know your choice). Start with `LABEL_LIMIT = 50` to check that everything works. A full run of our 7,365 reviews took about 46 minutes.

Things to know:
- The row number of your file becomes the review id.
- Notebook 01 needs two sets of human labels with the columns `case_id`, `toxicity_clean`, `irony_clean`. Change the two paths in `settings.py` or skip 01.
- The summary tables in 04 have columns for our three games (CS2, GTA V, PUBG). With other games, rename those columns in section 5.
- The last part of 01 and the last cell of 05 only make sense with our data. They skip themselves when `DATA_SOURCE` is not `"current"`.

## What each mode writes

| Mode | Reads | Writes |
|---|---|---|
| `RERUN_GEMINI = False` | `data/` | `export_reproducible/gemini_labels_final_*.csv` (rebuilt master table), the spot-check file in `export_reproducible/toxic_evidence/` |
| `RERUN_GEMINI = True` | `export_reproducible/` | everything new, in `export_reproducible/`: labels, re-check, evidence, Sensemaker output |

Notebook 03 also checks that the rebuilt master table is the same as our saved one in `data/`.

## Running again

- **Default mode:** only `mode.json`, the master table and the spot-check file are written again, with the same content.
- **`RERUN_GEMINI = True`:** every Gemini answer is cached in `export_reproducible/` (`gemini_full_*.jsonl` for 02, `gemini_harm_recheck_*.jsonl` for 03, `toxic_evidence/*.jsonl` for 04). A second run skips what is already there, so it costs nothing and the csv files are written again from the cache.
- **For a fresh run from zero:** delete the `export_reproducible/` folder first. Do this too when you change the model or `DATA_SOURCE`, so old cache files are not reused.

## Know before you re-run Gemini

- Gemini at temperature 0 is close to repeatable, but not guaranteed to give the exact same label every time. Small differences are normal.
- **05 is the hard one to re-run.** Sensemaker is Google's own tool (downloaded into `export_reproducible/sensemaker_tools`, with its own virtual environment; needs internet and git). It can only call Gemini with an API key, not through Vertex AI, so it uses the AI Studio quota. On our key (tier 1), `gemini-3.5-flash-lite` allowed 15 requests per minute and a limited number per day. Our re-run got through the setup and the topic step, then hit 429 (quota) and 503 (busy) errors and paused until the daily limit reset; trying `gemini-3.5-flash` gave 402 (no prepaid credit). **This re-run did not succeed in our test.** Sensemaker did work when we ran the original project (`notebooks/sensemaker_topics.ipynb`), and that is the output on the website. That is why `05` shows our saved Sensemaker output by default. It is your choice: leave `RERUN_SENSEMAKER = False` in `05` (default) to use our saved output, or set it to `True` to run it yourself (run 02, 03 and 04 with `RERUN_GEMINI = True` first). If it fails on quota, set it back to `False`. Check your limits at https://aistudio.google.com/rate-limit first. `02` to `04` ran through Vertex AI in our run, which has its own quota.
- Calling Gemini needs `uv pip install python-dotenv` once (it is not in `uv.lock`) and `GEMINI_API_KEY` in `.env` in the repo root. Without the package, 02 stops with `No module named 'dotenv'`.
- Never commit `.env`.

## What is different from `notebooks/`

- Same cells in the same order. The saved-results / run-Gemini switch is in the first cell of 02. Paths and model settings come from `settings.py`.
- Gemini cells only run when `RERUN_GEMINI = True`. Otherwise the saved results are loaded.
- `02`: the bare `pip install` cells are gone (`uv sync --frozen` does it). Kaggle is only used when `DATA_SOURCE = "kaggle"`; that one needs `uv pip install "kagglehub[pandas-datasets]"`.
- `03`: new last section that rebuilds the master table. The original notebooks never wrote it.
- `03`: one more section (8) with the toxicity by recommendation and by irony tables from the Findings slide. The same section is in `notebooks/harm_recheck.ipynb` (section 7).
- `05`: two scratch cells that could not run (an undefined `f` and `checks`) were removed or fixed.
- Stored outputs are cleared so the notebooks are small and show what your own run produces.

## What we tested

- Default mode (`RERUN_GEMINI = False`), all five notebooks from top to bottom, each in its own fresh Python process (like one kernel each). Our files in `data/` stayed unchanged and the master table matches.
- Choosing `RERUN_GEMINI = True` in 02, then running 01, 03 and 04 in fresh processes: they all followed the choice. Choosing `False` again in 02 switched them all back. `DATA_SOURCE = "own"` without `RERUN_GEMINI = True` is refused with a clear message.
- A real re-run with `RERUN_GEMINI = True` (Vertex AI, on a Mac, in VS Code): `02`, `03` and `04` ran to the end with real Gemini calls and gave numbers close to ours (toxicity 47.8% before and 22.6% after the cheating rule, against 47.5% and 22.7% on the website; 1,662 toxic reviews, against 1,669). A few reviews failed (1 in `02`, 8 in `04`) and were left out. The `05` re-run with Sensemaker did not finish because of API quota. The Kaggle download (`DATA_SOURCE = "kaggle"`) was not tested.
