# Week 8 — The wide file: preprocessing, EDA & dimensionality reduction

Nine thousand three hundred rows by forty-eight columns, and for the first
time the student cannot look at the data and see whether they are right.

← [Back to the course index](../README.md)

| | |
|---|---|
| **What it checks** | Whether a student can process a file too wide to read, and defend every decision they made between the raw CSV and the figure — **CLO1 + CLO2** |
| **Format** | Five parts plus a bonus, marked out of 25 |
| **New material** | Only what breaks once you *process* data rather than only draw it |

## The case

The Federal Ministry of Health ran a national screening drive — a 200-patient
pilot in November 2025, then a national drive through 2026. Three unchecked
files land on the student's desk, along with a one-page memo from the analyst
who has since left. The memo makes four claims:

- the drive's mean HbA1c is 6.65%, so the population is pre-diabetic on average
- physical activity correlates **positively** with cholesterol (r = +0.25), so
  the exercise advice in the patient leaflet should be reviewed
- a PCA shows 95% of the variation in the lab panel is a single factor
- on the pilot cohort, which questionnaire version a patient received can be
  predicted at 66% accuracy, so the randomisation was uneven

Every one of those four sentences is arithmetically defensible. Every one of
them is wrong. Three of the five tasks are, in effect, the refutations.

## Contents

| Path | What it is |
|---|---|
| `assignments/TASKS.md` | Five parts, a bonus, the hygiene marks and the deduction list |
| `assignments/selfcheck.py` | Thirty seconds to confirm the toolkits and the data load on this machine |
| `assignments/edalib.py` | **New this week** — nineteen functions, built on `vizlib` |
| `assignments/vizlib.py` | **Week 3's, unchanged** |
| `assignments/geolib.py` | **Week 5's, unchanged** |
| `assignments/dashlib.py` | **Week 7's, unchanged** |
| `assignments/data/` | Three CSVs, one GeoJSON, one five-row worked example, and `DATA_DICTIONARY.md` |

`tslib.py` is not carried forward. There is a date column and it has to be
parsed correctly, but nothing this week is a time series.

## Assignments

| Task | Covers | Marks |
|---|---|---|
| Setup & hygiene | Structure, reproducibility, a stated seed, no hand-edited data | 2 |
| A | **Process** — audit three files on 48 columns, fix them, and a decisions table | 4 |
| B | **Statistics** — the summary table, the missingness *mechanism*, and the imputation priced | 3 |
| C | **Explore** — four figures, and the reversal drawn rather than mentioned | 4 |
| D | **Reduce** — ten steps of PCA by hand on five patients, then PCA on the panel | 4 |
| E | **The honest number** — the column that must not be there, selection against extraction, and the leak measured | 3 |
| F | *Bonus, reported separately* — real wide data, or break your own PCA, or the leak as a curve | 5 |

Full brief in [`assignments/TASKS.md`](assignments/TASKS.md).

## What makes this week different

**You cannot see whether you are right.** Every week up to now ended in a
figure, and a figure can be checked by looking at it. This week ends in a
*processed dataset*, and the four ways it can be silently wrong are the
week's content:

1. **The hole you filled changed the answer.** Blanks are not missing at
   random. `hba1c_pct` is blank in **46.2%** of patients whose glucose was
   under 100 and **3.1%** of those over 126, because the clinic ordered the
   test when the glucose gave it a reason to. Mean-imputing that column
   leaves the bias exactly where it was and cuts the standard deviation by
   **15%**, taking a sixth of its correlation with glucose down with it.
2. **One number hid two opposite stories.** Week 7's reversal was a rate
   that rose while every group fell. Here it is a correlation: pooled
   **+0.25**, and **−0.73** to **−0.75** inside every one of the three
   urbanicity groups. If the leaflet goes out on the pooled number, the
   Ministry advises 57 million people to exercise less.
3. **PCA answered a question about the units.** One column is a self-reported
   income in rupees and it is **99.9968%** of the raw total variance, so an
   unscaled PCA reports PC1 = **99.997%** and PC1 *is* that column. The memo's
   third claim is a true fact about a spreadsheet.
4. **The score was about your own test set.** On the 200-row pilot, selecting
   the best 10 of 496 engineered features on all the rows first predicts a
   **randomised** questionnaire arm at **0.661**. Done honestly, the same
   model scores **0.5275** against a chance rate of **0.5250**. The gap is
   **+0.134** and it is worth nothing.

**Three kinds of column that a CSV cannot tell apart.** The data dictionary
marks every column `measured`, `derived`, `after` or `admin`, and the
distinction carries three of the week's marks. A **derived** column is
arithmetic on its neighbours — `glucose_mmol` is `glucose_mgdl` ÷ 18.0182,
and `ldl_calc_mgdl` is Friedewald on three others — so putting it beside its
parents in a heatmap or a PCA is voting twice for one measurement. An
**after** column was recorded after the outcome: `meds_dispensed` alone
scores **0.9686** against a baseline of **0.7410**, which is the signature of
a column that cannot be used and must be found.

**The derived columns are mostly invisible to a correlation check.** Six of
the 31 numeric columns are an exact linear combination of others, in two
dependent sets, and only one of the six has a pairwise correlation above
0.97 with anything. `edalib.twin_columns()` has a `dependent` key for exactly
this, and a third derived column — `egfr`, a power law — is not linearly
recoverable at all and can only be found by reading the dictionary.

**Three rules for `k`, three different answers.** The 95% variance rule says
**19** of 24 components, which discards five columns and is not a reduction.
The elbow says **4**, which keeps 53% of the variance. A cross-validated
model says **6** gets 99% of what all 24 columns achieve, and LDA gets there
in **one**. All three rules are in the lecture; picking one and defending it
is the mark.

**scikit-learn is optional for four of the five tasks.** `edalib.pca_fit()`
is six lines of numpy and matches `sklearn.decomposition.PCA` to 1e-8. Only
Task E needs the real thing — the same reason `tslib` shipped its own treemap
and `geolib` needs no GIS stack.

## The datasets

Synthetic, fixed seed, generated for CDB601220. The geography is the **same
fictional federation as Weeks 5, 6 and 7** — 24 districts over 66–74°E,
24–36°N — with matching codes, names, populations and areas, and
`regions.geojson` is byte-identical to Week 7's, so anything built in those
weeks still joins.

| File | Rows | Cols | What it carries |
|---|---|---|---|
| `screening_panel.csv` | 9,300 | 48 | One screening visit per row: the patient, a 26-column lab panel, three instrument-housekeeping columns, a randomised questionnaire arm, and the label |
| `lab_batches.csv` | 39 | 7 | The laboratory register: machine, site, calibration date, offset, technician |
| `district_health.csv` | 25 | 12 | The district register: population, households, clinics, screened, diagnosed |
| `regions.geojson` | 24 | — | The boundaries, plain GeoJSON — no `geopandas` needed |
| `pca_five.csv` | 5 | 3 | Five patients, two measurements, chosen so the ten-step derivation comes out exact. No defects |

The panel is 9,300 rows for 9,000 patients for a reason, fourteen of its
columns come back from `read_csv` as text for a reason, and it is shuffled
for a reason. None of those reasons is written down where a student can read
it.

**Twenty kinds of defect** are spread across the three CSVs — sixteen, three
and one. The counts are published in `TASKS.md`; the list is not. One of the
twenty affects six rows; another affects every row in the file.

## The distinction the week turns on

**A measurement is not a number you computed from measurements, and neither
is a number recorded afterwards.** A CSV shows all three as columns of
floats. The consequences are a double-counted measurement in a PCA, a
heatmap that reports a division by 18.0182 as two instruments agreeing, and
a model with an AUC of 0.994 that predicts the past. It is in the data
dictionary, in those words, with a `kind` on every one of the 48 columns, and
it is still the line most likely to be missed.

## Expected results

Recomputed from the committed files with the shipped `edalib`, before the
brief was written. The full set, grouped by the task it belongs to, is in
`TASKS.md`.

| Check | Expected |
|---|---|
| Panel rows / distinct `patient_id` | **9,300** / **9,000** |
| Byte-identical duplicate rows / repeated keys whose rows disagree | **240** / **60** |
| Columns `read_csv` returns as text / as numeric | **14** / **34** |
| Spellings of `sex` / `smoking` / `district_name` | **8** / **12** / **62** for 24 districts |
| `visit_date` in `dd/mm/yyyy` — fail a month-first parse / silently misread | **339** / **194** |
| `hba1c_pct` unusable, blank or coded | **2,646** = **28.5%** of rows |
| `hba1c_pct` blank rate, glucose under 100 / over 126 | **46.2%** / **3.1%** |
| Mean `vitd_ngml` with the `9999` code left in / removed | **128.23** / **20.94** |
| Rows after de-duplication / prevalence of `diagnosis` | **9,000** / **0.2590** |
| **Mean HbA1c:** complete-case / mean-filled / regression-filled / **audited truth** | **6.650** / **6.650** / **6.485** / **6.48** |
| … its sd under the same four | **0.796** / **0.674** / **0.786** / **0.81** |
| … `r` with `glucose_mgdl` under the same three fills | **+0.909** / **+0.758** / **+0.934** |
| **`r`(activity, cholesterol): pooled / within every group** | **+0.2518** / **−0.726** to **−0.751** |
| Numeric pairs at `\|r\| > 0.95` / columns in a dependent set | **2** / **6**, in **2** sets |
| `r(diagnosis, meds_dispensed)` / `r(diagnosis, questionnaire_arm)` | **+0.9204** / **−0.0008** |
| `r(diagnosed, population)` across 24 districts | **+0.9766** |
| `r(positive rate, population)` | **−0.0592** |
| Top 3 districts by count / by rate / on both lists | D17, D09, D24 / D04, D07, D01 / **0** |
| **PCA unscaled:** PC1 / `k` for 95% / PC1's column | **99.997%** / **1** / `income_household_pkr` |
| **PCA standardised, 24 core columns:** PC1…PC5 | **17.9, 14.0, 12.2, 8.6, 4.9** |
| … `k` for 80% / 90% / 95% / the elbow | **12** / **17** / **19** / **4** |
| Model accuracy: baseline / all 24 / PCA k=4 / PCA k=19 / LDA k=1 | **0.741** / **0.871** / **0.854** / **0.869** / **0.870** |
| `meds_dispensed` alone / the 24 columns with it added | **0.9686** / **0.9753** (AUC **0.9938**) |
| **The leak, pilot cohort:** chance / honest / leaked / gap | **0.5250** / **0.5275** / **0.6610** / **+0.1335** |
| `distance_fidelity()`: PCA 2-D / t-SNE / t-SNE of pure noise | **+0.695** / **+0.546** / **+0.259** |

The Ministry did not discover that exercise raises cholesterol, and it did
not discover a single dominant factor in the lab panel. It averaged a column
over the patients who happened to be tested, correlated two variables across
three groups that differ in both, and ran PCA on rupees.

## Carried forward

`TASKS.md` opens with a table mapping every Week 1–7 idea to the task where
it returns. The three load-bearing ones:

- **Week 1's "missing is not zero"**, which this week becomes *a code is not
  a blank and a blank is not an accident*. One hundred rows carrying `9999`
  move a mean by a factor of six.
- **Week 7's reversal**, which stops being a KPI tile and becomes a
  correlation. Same confounding, same decomposition, read through a scatter
  plot instead of a rate.
- **Week 5, 6 and 7's denominator lesson**, now at its strongest: the count
  map and the rate map share **zero** of their top three districts, and the
  Ministry is siting six clinics with the figure.

## Teacher material

The generator, the defect list and the model answers are **not** in this
repository, and `.gitignore` blocks `*TEACHER*`, `*_KEY*`, `*ANSWER*`,
`solution/` and `make_task.py` from ever being committed here. The twenty
defects are recoverable from the Expected results table above, which is why
that table gives confirmations rather than mechanisms.

## One sentence to leave with

A figure can be checked by looking at it; a processed dataset cannot — so
every decision you made between the raw file and the figure has to be
written down, priced, and defensible to someone who will never see the file.
