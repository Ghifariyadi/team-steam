# Irony and toxicity in Steam reviews

Final project for COMPSS 211A (UC Berkeley). Team: Richard Zhang, Josh Nelson, Muhammad Ghifariyadi. Website: **https://ghifariyadi.github.io/team-steam/**

## For graders: where to find what

*This section is only to help with grading and will be removed afterwards. After that, this repository stays up as a portfolio project for job seeking.*

Where each requirement is. Each item links to its source.

**The website must include** ([open it](https://ghifariyadi.github.io/team-steam/))

- The research question and social-science motivation: [Overview](https://ghifariyadi.github.io/team-steam/#overview)
- The data source, provenance, unit of analysis, coverage, access, and ethical considerations: [Data](https://ghifariyadi.github.io/team-steam/#data-method)
- Methods explained clearly, including important preprocessing, parameters, comparisons, and validation checks: [Method & codebook](https://ghifariyadi.github.io/team-steam/#method), [Agreement](https://ghifariyadi.github.io/team-steam/#scale-up), [Refined version](https://ghifariyadi.github.io/team-steam/#recheck)
- Findings supported by readable figures or tables: [Findings](https://ghifariyadi.github.io/team-steam/#findings), [Topic modeling](https://ghifariyadi.github.io/team-steam/#topics)
- Interpretation, social-science implications, limitations, and claims the evidence does not support: [Interpretation & limitations](https://ghifariyadi.github.io/team-steam/#interpretation)
- Reproducibility information, a repository link, and references: [Reproducibility](https://ghifariyadi.github.io/team-steam/#repro), references in [Method & codebook](https://ghifariyadi.github.io/team-steam/#method)

**The repository must include**

- A clear README with setup instructions and the actual run order: [Run the code](#run-the-code) below and [`notebooks/reproducible/README.md`](notebooks/reproducible/README.md)
- Organized notebooks and scripts with distinct, understandable roles: [`notebooks/reproducible/`](notebooks/reproducible/) (`01` to `05`), [`scripts/`](scripts/), [`prompts/`](prompts/)
- The pinned environment files and safe data-access or reconstruction instructions: [`pyproject.toml`](pyproject.toml), [`uv.lock`](uv.lock), [`.python-version`](.python-version), [`.env.example`](.env.example), and [Run the code](#run-the-code) for downloading the Kaggle data again
- Code and outputs that agree with the website: kappa in [`kappa_test.ipynb`](notebooks/kappa_test.ipynb), the 47.5% and 22.7% in [`harm_recheck.ipynb`](notebooks/harm_recheck.ipynb) (section 6), the toxicity by recommendation and by irony tables in [`reproducible/03_harm_recheck.ipynb`](notebooks/reproducible/03_harm_recheck.ipynb) (section 8), the topics in [`sensemaker_topics.ipynb`](notebooks/sensemaker_topics.ipynb). Each has a tidier copy in `notebooks/reproducible/`. Our saved results are in [`data/`](data/), or you can check the outputs in [`notebooks/reproducible/`](notebooks/reproducible/).
- No credentials, restricted data, or accidental large files: [`.gitignore`](.gitignore), [`.env.example`](.env.example), [`data/`](data/)

## The project

- **Research question:** How do literal, mixed and ironic evaluations intersect with mentions of toxicity (e.g. race discrimination) in Steam reviews, and do reviews that mention toxicity recommend games less?
- **Social-science motivation:** Gamer culture tends to be toxic, but there has to be a limit, especially when it involves racism. Where exactly that limit sits is debatable. In this project we explore the patterns of toxicity in Steam reviews of Counter-Strike 2, PUBG and GTA V, and how reviews that mention toxicity relate to whether the reviewer recommends the game. We also look at how irony and toxicity fit together. Because we see toxicity as the most urgent part, we focus most of the project on it: we uncover its patterns and give recommendations to stakeholders such as Steam, to help improve content moderation.
- **Data:** 7,365 reviews of Counter-Strike 2 (3,017), PUBG: BATTLEGROUNDS (2,404) and Grand Theft Auto V (1,944), from KieranPoc's Kaggle Steam reviews dataset (`weighted_score_above_08.csv`, already filtered to a weighted score above 0.8, so a subset). About 80% are not in English. 7,363 have text and get a label. One review is the unit of analysis.
- **Coverage:** Three games, all languages (about 80% not English), only reviews with a weighted score above 0.8. Our files do not include the review dates, so we cannot say which period it covers.
- **Ethics:** The reviews are public on Steam, and we took them from a public Kaggle dataset. We show only censored examples on the website. The review text was sent to Google's Gemini to be labeled. We measure how often reviews mention toxicity, not who wrote them or what kind of person they are.
- **Method:** Gemini (`gemini-3.5-flash-lite`, temperature 0) labels every review from a written codebook. A second pass re-asks about the toxic ones with a rule that cheating complaints alone are not toxic. Gemini then quotes the toxic words, and Google's Sensemaker finds topics.
- **Human check:** 90 reviews were labeled blind by humans: two annotators together (one set of labels) and a third on their own. Cohen's kappa between the two sets: 0.845 for toxicity, 0.903 for irony.

| Game | Labeled reviews | Toxicity, first pass | Toxicity, with cheating rule | Irony |
|---|---:|---:|---:|---:|
| Counter-Strike 2 | 3,017 | 49.9% | 27.9% | 32.9% |
| Grand Theft Auto V | 1,944 | 39.7% | 16.8% | 19.7% |
| PUBG: BATTLEGROUNDS | 2,402 | 50.9% | 20.8% | 19.4% |
| All three | 7,363 | 47.5% | 22.7% | 25.0% |

- **Main result:** After the cheating rule, 22.7% of reviews are toxic (47.5% before; most of those were complaints about cheaters) and 25.0% are ironic. Among the 1,669 toxic reviews, personal insults are the most common type (48.5%) and identity attacks the second (25.9%). Sensemaker on 100 of them found four main topics, led by xenophobic and nationality-based discrimination (34%).
- **Limitations:** These are Gemini's labels. We have not checked the full run against humans, and not at all on non-English reviews. The cheating rule was written after we saw the first-pass results. The toxic words, types and topics are Gemini's and no human has checked them; the topics come from only 100 of the 1,669 toxic reviews. On the 10-review trial Gemini matched the human label 9 of 10 times for toxicity and 10 of 10 for irony, but those were all human-positive cases and the codebook was tuned on them, so that is a best case, not an accuracy estimate. A yes label means the review text says it, not that the event happened.
- **What we claim:** On these three games, with this codebook and rule, Gemini labels about a fifth of reviews as toxic and a quarter as ironic. We do not claim it is accurate on non-English reviews, that 22.7% describes Steam as a whole, or that the toxic types and topics are human-verified.
- **Data and privacy:** Committed: the human pilot labels, Gemini's labels, the toxic-words evidence and the Sensemaker output (review text, labels, short reasons, quotes, topics). User IDs are not included. Not on GitHub: `.env`, API keys, Google Cloud credentials, `data/raw/`, `data/private/`.
- **Team roles:** We worked on the whole project together and set its direction together, but each of us led one part. Richard Zhang spent the most time on the groundwork before scaling up, including the codebook. Muhammad Ghifariyadi focused on the scale-up: checking agreement between the human labels, running Gemini on every review, spotting the cheater problem and refining the rule, working out the findings, and running topic modeling with Sensemaker. Josh Nelson helped decide where to focus the research after we saw the scale-up results, and helped with some of the technical work in the scale-up after the rule was refined. He then focused on the interpretation, limitations and recommendation, and labeled the 90 pilot reviews together with Muhammad Ghifariyadi for the kappa test.
- **AI use:** We did most of the work ourselves first. We tested each step, then used AI tools to help clean up and speed up the code. We checked the results ourselves at every step, especially whenever something broke. For the website, we also used AI tools for help, and took design references from [Framer](https://www.framer.com) and [Details.so](https://www.details.so), a library of web design examples. Separately, Gemini labeling the reviews is part of our research method, not a helper tool, and is described under Method above.

## Run the code

**Run the code only from `notebooks/reproducible/`**: pick the `.venv` environment as the notebook kernel, then Run All `01` to `05` in order. The original notebooks in `notebooks/` are kept only as a reference (see below), so there is no need to run them. By default it reuses our saved Gemini results: **no API key, no cost, and nothing in `data/` changes** (new files go to `notebooks/reproducible/export_reproducible/`). The switch to call Gemini again, or to use your own data, is in the first cell of `02`. Details: [notebooks/reproducible/README.md](notebooks/reproducible/README.md).

```bash
uv sync --frozen                              # the environment (needs uv and Python 3.13: https://docs.astral.sh/uv/)
uv pip install python-dotenv                  # only to call Gemini again; then cp .env.example .env and add GEMINI_API_KEY (Vertex AI: docs/vertex-ai-setup.md)
uv pip install "kagglehub[pandas-datasets]"   # only to download the Kaggle data again
```

Never commit `.env`. Re-running Sensemaker (`05`) is optional and separate from the switch in `02`: it has its own switch, `RERUN_SENSEMAKER` (off by default, so `05` shows our saved output). It also needs internet and git: it clones Sensemaker and sets up its own environment. If it fails on quota, set the switch back to `False`.

**How long it takes:**
- **Saved results (default):** a few minutes for all five notebooks, because it only reads our files.
- **Calling Gemini again:** about 1 hour in our run. `02` took 42 min (7,365 reviews), `03` 14 min (3,520) and `04` 4 min (1,662). `01` takes seconds. The Sensemaker re-run in `05` did not succeed in our test because it hit the API quota (it can only use an API key, not Vertex AI). Sensemaker did work in our original project run, and that is the output on the website, so `05` shows that saved output by default. Times depend on Gemini's rate limits. To test first, set `LABEL_LIMIT = 50` in `02` and `SAMPLE = 100` in `03`.
- **Numbers when you run it again:** The 47.5% and 22.7% on the website are from our first run (`notebooks/harm_recheck.ipynb`). If you run it again in `notebooks/reproducible/03_harm_recheck.ipynb`, the result is about the same. Our own re-run gave 47.8% and 22.6%.

**If a notebook or pipeline fails,** let Muhammad Ghifariyadi know: ghifariyadi@berkeley.edu or ghifariyadi.muhammad@gmail.com.

## Reference: our original notebooks (`notebooks/`)

These produced our numbers. They are **a reference, not what you run**: each has a tidier Run-All copy in `notebooks/reproducible/` (`01_` to `05_`), which is easier to read. If something in the reproducible copy looks off, check how it was done in the original here.

- `kappa_test.ipynb`: kappa between the two sets of human labels on the 90-review pilot (`data/blind_labelling_annotator_1.csv` and `_2.csv`).
- `scale_up.ipynb`: tests Gemini on 10 reviews, then labels all 7,363 (first pass, 47.5% toxic). Output `data/gemini_labels_*.csv`; every label is cached in `data/gemini_full_*.jsonl`, so a re-run costs nothing.
- `harm_recheck.ipynb`: re-asks about the 3,499 toxic reviews with the cheating rule; 1,669 stay toxic (22.7%). Section 7 gives toxicity by recommendation and by irony (Findings slide). Output `data/gemini_harm_recheck_*.csv`. The master table `data/gemini_labels_final_*.csv` (first-pass, re-check and final label) is rebuilt by `reproducible/03_harm_recheck.ipynb`.
- `toxic_evidence.ipynb`: for the 1,669, up to 3 exact toxic phrases with a type and a target. Output `data/toxic_evidence/`, plus a 30-row spot-check file for a human to fill in.
- `sensemaker_topics.ipynb`: Sensemaker topics for the toxic reviews. `SAMPLE = 100` is the run on the website. Output `data/sensemaker_topics/out_<N>/`. The free Gemini quota hit rate limits, so use a paid key for the full run.
- `scripts/`: `steam_labeling.py` (labeling with parallel requests, retries and cache), `harm_recheck.py` (re-check), `toxic_evidence.py` (toxic words).
- `prompts/`: `codebook_exact.txt` (first pass), `cheating_rule.txt` (added after the codebook in the second pass), `toxic_evidence.txt`, `sensemaker_context.md`.

Other folders: `data/` (all labels, evidence and caches), `index.html` (the website), `archive/` (older pages), `others/` (Richard's side-track workflow, not on the website), `docs/` (Vertex AI setup).

## Website

`index.html` is the site (GitHub Pages). Its numbers are written in the file and come from `data/gemini_labels_final_*.csv` and `data/sensemaker_topics/out_100/`. The toxic-words results are only in `archive/details.html` (open it at `https://ghifariyadi.github.io/team-steam/archive/details.html`). The site is public, so no restricted data or credentials in these files.
