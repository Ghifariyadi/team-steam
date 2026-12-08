# Irony and toxicity in Steam reviews

Final project for COMPSS 211A (UC Berkeley). Website: **https://ghifariyadi.github.io/team-steam/**

## Project overview

- **Research question:** How do literal, mixed and ironic evaluations intersect with mentions of toxicity (e.g. race discrimination) in Steam reviews, and do reviews that mention toxicity recommend games less? We study 7,365 reviews of Counter-Strike 2, PUBG and GTA V, labeled by Gemini from a written codebook.
- **Team members:** Richard Zhang, Josh Nelson, Muhammad Ghifariyadi
- **Unit of analysis:** One Steam game review
- **Data source:** KieranPoc's Kaggle Steam reviews dataset (`weighted_score_above_08.csv`), loaded with `kagglehub`. The file is already filtered to reviews with a weighted score above 0.8, so it is a subset, not every review. We keep three games: 7,365 reviews (7,363 have text and get a label). About 80% are not in English.
- **Main result:** Gemini flags toxicity in **22.7%** of the reviews (after a rule that cheating complaints alone are not toxic) and irony in **25.0%**. Our first pass, without that rule, gave 47.5% for toxicity, and most of those were complaints about cheaters. Counter-Strike 2 has the most irony (32.9%). Among the 1,669 toxic reviews, personal insults are the most common type (48.5%) and identity attacks the second (25.9%). A Sensemaker run on 100 of them found four main topics, led by xenophobic and nationality-based discrimination (34%).
- **Important limitation:** These are Gemini's labels. Three people did the human labeling on a 90-review pilot: two annotators labeled together and agreed on one set of labels, and a third annotator labeled the same reviews on their own. Cohen's kappa compares those two sets (0.845 for toxicity, 0.903 for irony). We have not checked the full-run labels against humans, and not at all on non-English reviews. The cheating rule was written after we saw the first-pass results. The toxic words, types and topics are Gemini's own and no human has checked them yet, and the topics come from only 100 of the 1,669 toxic reviews.

## What each notebook is for

Each notebook answers one question. They run in order because each one uses the result of the one before (the first one stands alone). The first name is our original notebook in `notebooks/`. The second is its copy in `notebooks/reproducible/`, which anyone can Run All **without an API key** (it reuses our saved results, see [its README](notebooks/reproducible/README.md)).

| Notebook | The question it answers | What you should see | On the website? |
|---|---|---|---|
| `kappa_test` / `01_kappa_test` | Can we trust the human labels? Do the two sets of human labels agree? | Cohen's kappa: toxicity 0.845, irony 0.903 | Yes, the agreement slide |
| `scale_up` / `02_scale_up` | What does Gemini label for every review (first pass), and does it match the humans on a 10-review trial? | 7,363 reviews labeled, 47.5% flagged toxic | Yes, the 47.5% |
| `harm_recheck` / `03_harm_recheck` | Is 47.5% too high? A review that only complains about cheating should not count as toxic. We ask Gemini again about the flagged ones with that one extra rule | 47.5% drops to 22.7% (1,669 reviews) | Yes, the main result |
| `toxic_evidence` / `04_toxic_evidence` | Why is each toxic review toxic? Gemini points at the exact words, their type (insult, identity attack, threat, ...) and who they are aimed at | 94% of toxic reviews have a quote that really is in the review. Insult at a person is the most common type (49%) | No. It checks and describes the labels |
| `sensemaker_topics` / `05_sensemaker_topics` | What kinds of toxicity show up? Google's Sensemaker groups the toxic reviews into topics | 4 main topics plus "Other" (34 / 26 / 24 / 13 / 3 on 100 reviews) | Yes, the topics slide |

## Start here

Needs [`uv`](https://docs.astral.sh/uv/) and Python 3.13.

```bash
uv sync --frozen
```

Then select the `.venv` environment as the Python interpreter and notebook kernel in VS Code.

Copy `.env.example` to `.env` and fill in one of the two backends:

- **AI Studio:** `GEMINI_API_KEY=...`
- **Vertex AI:** see **[docs/vertex-ai-setup.md](docs/vertex-ai-setup.md)** for the step-by-step setup.

Never commit `.env`.

The Sensemaker notebook needs `GEMINI_API_KEY` in `.env`. It clones Sensemaker into `../sensemaker_tools`, outside this repository.

## What goes where

```text
.
├── README.md        this file
├── index.html       the project website (GitHub Pages): the summary page, text and numbers are written in the file
├── archive/         older pages kept for reference, not the main site: details.html, alt.html, alt-content.html, content.md
├── notebooks/       analysis, in run order (below)
│   └── reproducible/   copies of the notebooks that anyone can Run All without touching our files (see its README)
├── scripts/         labeling code the notebooks call
├── prompts/         the codebook, the cheating rule, the toxic-words prompt and the Sensemaker context
├── data/            human labels, Gemini labels, toxic-words evidence, Sensemaker output and caches
├── others/          Richard's side-track labeling workflow, not part of the website (see its README)
├── docs/            setup notes (Vertex AI)
├── pyproject.toml   Python and package requirements
└── uv.lock          exact versions
```

## Run order

1. `notebooks/kappa_test.ipynb` measures how well the two sets of human labels agree on the 90-review pilot (`data/blind_labelling_annotator_1.csv` and `_2.csv`, one file per set).
2. `notebooks/scale_up.ipynb` loads the dataset, tests Gemini on 10 reviews, and labels all reviews (first pass). Its last cells add the toxicity re-label summary. Output: `data/gemini_labels_gemini-3.5-flash-lite.csv`. Every finished label is cached in `data/gemini_full_*.jsonl`, so a re-run skips what is saved and costs nothing.
3. `notebooks/harm_recheck.ipynb` re-asks Gemini about the 3,499 reviews labeled toxic, with the full codebook plus the cheating rule (`prompts/cheating_rule.txt`). Output: `data/gemini_harm_recheck_gemini-3.5-flash-lite.csv` and `.jsonl`. It does not change the first-pass files. Set `SAMPLE = 100` for a quick test, `None` for all. The master table `data/gemini_labels_final_*.csv` (first-pass label, re-check label and final label for all 7,363 reviews) is committed. The original notebooks do not write it; `notebooks/reproducible/03_harm_recheck.ipynb` rebuilds it.
4. `notebooks/toxic_evidence.ipynb` asks Gemini, for each of the 1,669 reviews that are still toxic, for up to 3 exact words or phrases, a type and a target (`prompts/toxic_evidence.txt`). Output: `data/toxic_evidence/` (one row per quote, plus a 30-row spot-check file for a human to fill in).
5. `notebooks/sensemaker_topics.ipynb` runs Google's Sensemaker on the toxic reviews to find topics (it reads `data/gemini_harm_recheck_*.csv` and keeps `harm_mention_v2 == "yes"`). Set `SAMPLE = 100` for a test (the run shown on the website) or `None` for all 1,669. Output: `data/sensemaker_topics/out_<N>/`. The free Gemini quota hit rate limits many times in the 100-review run, so a paid key is safer for the full run.
6. To run all of this again without touching our notebooks or `data/`, use `notebooks/reproducible/`. By default it reuses our saved Gemini results (no API key), and it writes new files only to `notebooks/reproducible/export_reproducible/`. Its README explains how to switch to other data.
7. The website numbers come from `data/gemini_labels_final_*.csv`, `data/toxic_evidence/` and `data/sensemaker_topics/out_100/`, and are written into `index.html` (and the older pages in `archive/`).

Scripts: `scripts/steam_labeling.py` runs the labeling (parallel requests, retries, cache). `scripts/harm_recheck.py` runs the toxicity re-check. `scripts/toxic_evidence.py` runs the toxic-words pass.

### Prompts

- `prompts/codebook_exact.txt` is the system prompt for the first pass.
- `prompts/cheating_rule.txt` is added after the full codebook in the second pass. The codebook itself is unchanged.
- `prompts/toxic_evidence.txt` is the prompt for the toxic-words pass.
- `prompts/sensemaker_context.md` is the background text given to Sensemaker. Sensemaker has no setting for the number of topics.

## Data and privacy

- **Source and access method:** Kaggle dataset above, collected from the Steam reviews API, loaded with `kagglehub`.
- **Coverage:** Counter-Strike 2 (3,017), PUBG: BATTLEGROUNDS (2,404; 2,402 have text), Grand Theft Auto V (1,944).
- **What is committed:** the human pilot labels, Gemini's labels, the toxic-words evidence and the Sensemaker output (review text, labels, short reasons, quotes and topics). User IDs are not included.
- **What stays out of GitHub:** `.env`, API keys, Google Cloud credentials, anything in `data/raw/` or `data/private/`.
- **How to rebuild the data:** run `scale_up.ipynb`. It downloads the Kaggle file itself.
- A yes label means the review text says it, not that the reviewer did it or that the event happened.

## Results and interpretation

| Game | Labeled reviews | Toxicity, first pass | Toxicity, with cheating rule | Irony |
|---|---:|---:|---:|---:|
| Counter-Strike 2 | 3,017 | 49.9% | 27.9% | 32.9% |
| Grand Theft Auto V | 1,944 | 39.7% | 16.8% | 19.7% |
| PUBG: BATTLEGROUNDS | 2,402 | 50.9% | 20.8% | 19.4% |
| All three | 7,363 | 47.5% | 22.7% | 25.0% |

- **Evidence:** `notebooks/scale_up.ipynb` and `notebooks/harm_recheck.ipynb`.
- **Validation:** 90 reviews were labeled blind by humans: two annotators worked together and a third labeled on their own (kappa above). Gemini matched the human label on 9 of 10 trial reviews for toxicity and 10 of 10 for irony, but those were all human-positive cases and the codebook was tuned on them, so this is a best case, not an accuracy estimate.
- **Toxic types and topics:** Gemini quotes exact words from each toxic review and 96.2% of the quotes appear word for word in the review (the rest are dropped). The topics come from Sensemaker on 100 of the 1,669 toxic reviews. No human has checked either yet.
- **Strongest claim supported:** On these three games, with this codebook and rule, Gemini labels about a fifth of reviews as toxic and a quarter as ironic.
- **Claim not supported:** That Gemini is accurate on non-English reviews, that 22.7% describes Steam as a whole, or that the toxic types and topics are human-verified.

## Final project website

The site is `index.html` (the four-tab presentation) in the repository root. Older pages are in `archive/`: `details.html` (the full details), `alt.html` (the earlier version of the site) and `alt-content.html`, which reads `content.md` and renders it. The header of `index.html` has no button for `details.html` any more; open it at `https://ghifariyadi.github.io/team-steam/archive/details.html`. Their text and numbers are written directly in the files, so to change them edit the HTML and push to `main`. If a number changes, update it in `index.html`, and in `archive/details.html` if you still use it. Editing `content.md` only changes the `alt-content.html` page. GitHub Pages updates in 1 to 2 minutes. The site is public, so do not put restricted data or credentials in any of these files.

## Before submitting

- [ ] Every teammate can clone and open the repository.
- [ ] `uv sync --frozen` creates the supported environment.
- [x] The README gives the actual run order.
- [ ] Important notebooks run from top to bottom in a fresh kernel.
- [ ] Scripts can be run from the repository folder with their documented command.
- [ ] The website includes the required research, evidence, interpretation, limitation, reproducibility, and reference sections.
- [ ] Figures and reported values match the notebooks and scripts.
- [ ] The GitHub Pages URL works in a signed-out browser.
- [ ] A PDF snapshot of the website is ready as a presentation backup.
- [x] The data source, exclusions, and sharing limits are documented.
- [ ] No credentials, restricted data, or accidental large files are present.
- [ ] The final contribution of each team member is recorded.

### Project to-do

- [ ] Fill in the 30-row spot-check `data/toxic_evidence/toxic_evidence_spotcheck_*.csv` (the `human_ok` column is empty).
- [ ] Run Sensemaker on all 1,669 toxic reviews (`SAMPLE = None`). The website shows the 100-review run.
- [x] Rebuild `data/gemini_labels_final_*.csv` from the notebooks (done in `notebooks/reproducible/03_harm_recheck.ipynb`; not added to the original notebooks).
- [ ] Check Gemini against a human on a random sample of the full run, including non-English reviews.
- [ ] Decide whether to keep or drop the gender and age label (the label is still in the data; the research question on the website no longer mentions it).
- [ ] Have a teammate read the 161 non-cheating reviews that changed in the re-check (see `data/gemini_harm_recheck_*.csv`, where `harm_mention_v2` is `no` and the review does not mention cheating).
