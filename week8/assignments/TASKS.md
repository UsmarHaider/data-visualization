# Week 8 — The wide file: preprocessing, EDA and dimensionality reduction

**Five parts plus a bonus. Marked out of 25.**

Week 7 gave you four files and asked for one screen. Every mistake you could
make was a mistake about a *picture*: the wrong chart, the wrong scale, a
control that invited a sum the data would not support. You could always, in
the end, look at the thing and see whether it was true.

This week you cannot look. The file is **9,300 rows by 48 columns**, which is
wider than you can read and far wider than you can plot, and the work that
matters happens before any figure exists. You will fill in missing values,
drop columns, re-express the rest as components and feed the result to a
model — and every one of those steps can be done correctly, produce a
beautiful figure and a confident number, and be wrong in a way no chart
reveals.

Nothing new is being taught except the four failures that only exist once
you *process* data rather than only draw it:

1. **The hole you filled changed the answer.** Blanks are not missing at
   random. Fill one column with its own mean and you insert the average of
   the patients who *were* tested into the rows of the patients who were
   not — which shrinks the spread, flattens every correlation that column is
   in, and leaves the bias exactly where it was.
2. **One number hid two opposite stories.** Week 7's reversal was a rate
   that rose while every group fell. Its correlation twin is a pooled `r`
   with one sign and a within-group `r` with the other, and in this file it
   is worth **+0.25 against −0.74**.
3. **PCA answered a question about your units.** Variance has units, so the
   column written in the largest numbers becomes PC1 on its own. In this
   file that column is **99.9968%** of the raw total variance, and it is a
   self-reported income in rupees.
4. **The score was about your own test set.** Every step that *learns*
   something — an imputer's mean, a scaler's sd, a selector's shortlist,
   PCA's axes — must learn it from the training rows only. Fit it on
   everything first and the number you report is partly a measurement of
   your own answer key. You cannot find this by reading the code, because
   leaked code looks tidier than correct code.

| | Marks |
|---|---|
| **Setup & hygiene** | 2 |
| **Task A** — make the three files trustworthy | 4 |
| **Task B** — the statistics table, and the hole you filled | 3 |
| **Task C** — the EDA figure set, and the reversal | 4 |
| **Task D** — PCA: by hand, then on the file | 4 |
| **Task E** — reduce, select, and report an honest number | 3 |
| | **20** |
| **Task F** — *bonus, reported separately* | 5 |

Task F is marked out of 5 and reported separately. It is awarded only when
A–E are all at a passing standard, so finish those first.

---

## Where every week returns

Nothing here is new for its own sake. Each row is an idea you have already
been marked on, and where it is marked again — harder, because this time the
file is too wide to check by eye.

| From | The idea | Where it lands this week |
|---|---|---|
| **W1** | Missing is not zero | Task A — and this week a code is not a blank either |
| **W1** | Statistics alone are not enough (Anscombe) | Task B — the same `describe()`, four different shapes |
| **W1** | The question chooses the chart | Task C — four plots, four questions |
| **W2** | Preattentive channels, ranked | Task C — a 24×24 heatmap is a *lot* of channel for one figure |
| **W2** | Redundant coding | Task C and D — identity never by colour alone |
| **W3** | Declare every parameter | All of it. The imputation strategy and `k` are now parameters |
| **W3** | A chart can be arithmetically right and still wrong | Task C — the pooled correlation |
| **W3** | `vizlib.cvd_report()` | Task C — the palette is checked, not trusted |
| **W4** | A mean of rates is not a rate | Task A — district rates, and the pooled rate |
| **W5** | The channel budget, spent in the reader's order | Task C |
| **W5** | Normalize, and name the denominator in words | Task C's map, Task E's note |
| **W5** | A count map is a population map | Task C — here it is **+0.977** |
| **W6** | Audit before you believe a column | Task A, on 48 columns instead of 13 |
| **W7** | The aggregate moves the other way | Task C — the same failure, as a correlation |
| **W7** | Exclusivity before any part-to-whole | Task A — the derived columns are not independent parts |
| **W7** | Anything you decide, declare | Everywhere |

---

## Setup

Everything is in this folder. Nothing to download.

```bash
cd week8/assignments
python3 selfcheck.py       # confirms the toolkits and the data load
python3 edalib.py          # self-tests this week's new toolkit
```

**Requirements:** Python 3.9+, and:

```bash
pip install pandas numpy matplotlib seaborn scipy
pip install scikit-learn    # Task E needs it. Tasks A-D do not
```

| Path | What it is |
|---|---|
| `vizlib.py` | **Week 3's, unchanged** — palette, `lie_factor()`, `simulate_cvd()`, `cvd_report()`, `save_fig()` |
| `geolib.py` | **Week 5's, unchanged** — projections, Jenks `breaks()`, `choropleth`, `pcp`, `funnel_limits` |
| `dashlib.py` | **Week 7's, unchanged** — `channel_conflicts()`, `dashboard_grid()`, `kpi_tile()`, `shared_scale()` |
| `edalib.py` | **New this week**, built on `vizlib` the same way the other three are |
| `data/` | Three CSVs, one GeoJSON, one five-row worked example |
| `data/DATA_DICTIONARY.md` | What the columns **mean**, what unit they are in, and which of them are *derived* |

`tslib.py` is not carried forward. There is a date column in this file and
you will have to parse it correctly, but nothing this week is a time series.

### What is new in `edalib`

Nineteen functions: six audit checks, three on summary statistics, two on
what one number hides, and eight on reduction. Read the docstrings; they are
three or four lines each and they are most of Tasks A, B, D and E.

| Function | What it does |
|---|---|
| `audit_frame(df, key)` | One row per column: dtype, blanks, distinct values, range, and three flags — constant, text-that-should-be-numeric, contains a negative |
| `code_scan(df)` | Which columns carry operator codes, which code, and in how many rows. Never averages them |
| `missingness_report(df)` | Per column with blanks: whether the blanks **depend on another column**, as a standardised difference `d`. This is the MCAR / MNAR test |
| `duplicate_report(df, key)` | Exact duplicate rows, repeated keys, whether the repeats *conflict*, and in which columns |
| `twin_columns(df)` | Pairs above `\|r\| = 0.95`, **and** columns that are an exact linear combination of the others — which no pairwise correlation finds |
| `constant_columns(df)` | Near-constant columns on a *scale-free* measure, because `VarianceThreshold` is a unit trap |
| `stat_table(df)` | Mean, median, mode, sd, IQR, skew, kurtosis, cv — and `quote`, which applies one stated rule about which average to report |
| `centre_advice(x)` | One sentence: which average to quote for this column, and why |
| `outlier_fences(x)` | The 1.5×IQR fence and the z rule, their counts, and **where they disagree** |
| `pooled_vs_within(df, x, y, by)` | Pooled `r` against the within-group `r`s. Sets `reversal=True`. This is Week 7's `rate_decomposition()` for a scatter plot |
| `imputation_effect(df, col, on)` | What mean-, median- and regression-imputation each do to that column's mean, its spread and its correlation with another column |
| `pca_fit(X, standardise)` | PCA in six lines of numpy — centre, scale, eigendecompose, project. Matches `sklearn` to 1e-8. No install needed |
| `scale_sensitivity(df, cols)` | Runs PCA **with and without** standardising and prints the two answers side by side, plus the column that ate the unscaled one |
| `scree(ax, evr, target)` | A scree plot with the cumulative line, the target `k` *and* the elbow `k` — because they rarely agree. Returns both |
| `loading_table(components, cols)` | What each component is made of. If you cannot name PC1 in five words from this table, you cannot caption it |
| `variance_vs_signal(df, cols, target)` | Each column's share of variance against its association with the target. "Variance is not importance", as a table you can plot |
| `honest_vs_leaked(X, y, k)` | The same model scored twice — every step inside the pipeline, and the selection done on all the rows first. **The gap is the leak** |
| `distance_fidelity(X, E)` | Spearman `r` between high-dimensional and 2-D pairwise distances. This is the number behind "distances in a t-SNE plot lie" |
| `has_sklearn()` | Whether Task E's two helpers are available |

---

## The case

You work for the federation's **Federal Ministry of Health**. Last year the
Ministry ran a national non-communicable-disease screening drive: a pilot of
200 patients in November 2025, then a national drive from January 2026. Three
files land on your desk.

Nobody has checked any of them. The Ministry's own analyst has already left,
leaving behind a one-page memo with four claims on it:

- **"The drive's mean HbA1c is 6.65%, so the population is pre-diabetic on
  average."**
- **"Physical activity is positively correlated with cholesterol (r = +0.25).
  We should review the exercise advice in the patient leaflet."**
- **"A principal-component analysis shows that 95% of the variation in the
  panel is a single factor."**
- **"On the pilot cohort we can predict which questionnaire version a patient
  received with 66% accuracy, which suggests the two versions were not
  given out evenly."**

Every one of those four sentences is arithmetically defensible and every one
of them is wrong. Three of your five tasks are, in effect, the refutations.
The fifth is the figure set a careful analyst would have produced instead.

The Ministry wants two things from you: a processed dataset it can trust, and
a note saying what it may and may not claim from it.

---

## Before you process anything

The three CSVs carry **twenty kinds of deliberate defect**: sixteen in
`screening_panel.csv`, three in `lab_batches.csv`, one in
`district_health.csv`. The counts are published. The list is not — finding
them is Task A, and it is where most marks are lost.

Counts of *kinds*, not of rows: one of the twenty affects six rows, another
affects every row in the file.

Five things worth knowing before you start:

- **`district_health.csv` is 25 rows.** It is short enough to read, and its
  one defect can be found by reading it. It is also the same defect Week 7's
  register had, which is the third time you have met this mechanism.
- **`lab_batches.csv` is 39 rows.** All three of its defects can be found by
  reading it, and two of them can be found by `value_counts()`.
- **`screening_panel.csv` cannot be read.** Not one of its sixteen defects
  can be found by looking at the file. Every one is found by computing
  something, which is the whole difference between this week and Week 6.
- **Fourteen of the forty-eight columns come back from `read_csv` as text.**
  One of them has no business being text. Thirty-four come back numeric, and
  at least four of *those* have no business being averaged.
- **None of the twenty is exotic.** Every one is a mechanism from Weeks 1, 3,
  4, 6 or 7, or is named in this week's lecture. Six are mechanisms you have
  met at least twice already, which is why they are not listed.

---

## Task A · Make the three files trustworthy  (4 marks)

Write **one script** that reads the three raw CSVs and the GeoJSON, audits
them, fixes what it finds, and writes cleaned copies to `clean/`.

| | |
|---|---|
| The script runs top to bottom on the raw files, with no hand-edited CSV anywhere in your submission | 1 |
| An audit is **printed** — per file: dtypes, key uniqueness, duplicates, operator codes, blanks *with their mechanism*, impossible values, join misses, derived columns, near-constant columns, and the range of anything you will divide by | 1 |
| Defects found, and the fixes are correct | 1 |
| A decisions table: one row per decision, with **what**, **how you detected it**, **the rule you applied**, and **the number of rows or columns affected** | 1 |

The decisions table is the deliverable the marker reads first. Four columns,
one row per decision, as `partA_decisions.md` or printed by the script. A fix
with no rule behind it ("looked wrong, dropped it") is not a decision, it is
an edit.

`edalib.audit_frame()`, `code_scan()`, `missingness_report()`,
`duplicate_report()`, `twin_columns()` and `constant_columns()` between them
print most of the audit. Running them is not the mark; deciding what to do
about what they print is.

Four things that are judgement, not arithmetic:

- **A repeated key is not one finding, it is two.** A byte-identical row is
  a re-submission and one copy goes. A repeated key whose rows *disagree* is
  a different claim, and the rule you choose — keep the latest, keep the
  completest, average them — changes your answer. State it, and say what it
  cost.
- **Dropping a column and dropping a row are different claims.** This week
  you will drop columns, which is new and is the more dangerous of the two:
  a dropped row is 1/9000th of your evidence and a dropped column may be all
  of it. Every column you drop needs a reason that is not "it looked odd".
- **A blank is not always an accident.** Some of the blanks in this file are
  there *because of what the number would have said*. A column whose blanks
  depend on another column cannot be filled with its own mean without
  biasing it, and the test for that is Task B's first mark.
- **Two files disagreeing is a finding, not an error to smooth over.** When
  a total computed one way does not match the same total computed another
  way, the difference is a number with a meaning. Report it.

### If your audit is right, these come out

Every number below was recomputed from the committed files. They confirm the
audit; they do not tell you what was wrong.

**`screening_panel.csv` as filed**

| Check | Expected |
|---|---|
| Rows / columns | **9,300** / **48** |
| Distinct `patient_id` | **9,000** |
| Byte-identical duplicate rows | **240** |
| Rows carrying a repeated `patient_id` | **600** — i.e. **300** surplus rows, of which **60** have a key whose rows *disagree* |
| Columns `read_csv` returns as text / as numeric | **14** / **34** |
| Distinct spellings: `sex` / `smoking` / `diet_quality` | **8** / **12** / **6** |
| Distinct spellings: `district_code` / `district_name` | **26** / **62** — for 24 districts |
| `insurance`: cells `read_csv` shows as `NaN` | **338**, of which the file literally writes `N/A` in **338** and leaves **0** empty |

**The codes, and the blanks**

| Check | Expected |
|---|---|
| Blanks: `hba1c_pct` / `activity_score` / `insurance` / `bmi` / `albumin_gdl` | **2,381** / **444** / **338** / **218** / **154** |
| `hba1c_pct == -1` / `vitd_ngml == 9999` / `ferritin_ngml == -9` | **265** / **100** / **74** |
| `age_years == 999` / `age_years == 0` / `sbp_mmhg == 0` | **42** / **15** / **12** |
| `hba1c_pct`, unusable in total (blank **or** coded) | **2,646** = **28.5%** of rows |
| Rows where `dbp_mmhg >= sbp_mmhg` | **62** |
| Rows where `bmi` is outside 12–70 | **44** |
| Rows where `age_band` disagrees with `age_years` | **159** of the **9,243** rows with a usable age |

**The dates**

| Check | Expected |
|---|---|
| `visit_date` as `yyyy-mm-dd` | **8,767** |
| `visit_date` as `dd/mm/yyyy` | **533** |
| … of those, rows a **month-first** parse would *fail* on | **339** |
| … and rows a month-first parse would silently accept as a **different day** | **194** |

Those last two rows are the point. A parse that raises is a bug you will
find in ten seconds. A parse that succeeds on 194 rows and puts them in the
wrong month is a bug you will publish.

**The joins**

| Check | Expected |
|---|---|
| `batch_id` values not present in `lab_batches.csv` | **135** rows, **7** distinct unknown ids |
| `district_code` matching `district_health.csv`, both **as filed** | **8,600** of 9,300 |
| … after repairing both sides | **9,300** of 9,300 |
| `lab_batches.csv` rows / distinct `batch_id` | **39** / **38** |
| `lab_batches.csv` rows whose `calibration_date` is after the last visit | **1** |
| Distinct `machine` labels as filed / after repair | **6** / **4** |
| `district_health.csv` rows / rows that describe a district | **25** / **24** |
| Population over the 24 districts | **57,857,000** |
| … if the extra register row is kept | **60,747,000** — which is not the federation's population |

**Near-constant, and the derived columns**

| Check | Expected |
|---|---|
| Columns with exactly one distinct value | **1** (`panel_version`) |
| Columns where one value covers more than 99.5% of rows | **1** more (`consent_flag`: **6** rows of 9,300 carry the other value) |
| Pairs of numeric columns with `\|r\| > 0.95` | **2** |
| Pairs with `\|r\| > 0.80` | **5** |
| Columns that are an **exact linear combination** of other columns | **6**, forming **2** dependent sets. Only one of the six has a pairwise correlation above **0.97** with anything, so five of them are invisible to a heatmap |
| `r(glucose_mgdl, glucose_mmol)` | **0.999999** — the rounding in the file is the only reason it is not 1 |
| `ldl_calc_mgdl − (chol_total_mgdl − hdl_mgdl − trig_mgdl/5)`, largest absolute value | **0.14** — i.e. rounding |

**After the clean pass**

These assume the rule *resolve a repeated `patient_id` by keeping the latest
`visit_date`*. Another stated rule gives slightly different numbers, which is
fine, and is why the rule is a mark.

| Check | Expected |
|---|---|
| Rows | **9,000**, one per patient |
| Distinct `district_code` / `district_name` | **24** / **24** |
| `sex` | **F 4,604** / **M 4,396** |
| `smoking` | never **5,221**, current **2,062**, former **1,717** |
| Prevalence of `diagnosis` | **0.2590** (**2,331** of 9,000) |
| … as filed, with the duplicates left in | **0.2584** |
| `district_code` join to the repaired register | **9,000** of 9,000 |

That second-to-last pair is worth a sentence in your decisions table. The
duplicates move the headline prevalence by **0.06 percentage points**, which
is nothing — and a student who therefore skips the de-duplication has argued
that a thing does not matter by measuring only the one place it happens not
to. Task E measures a place where it does.

---

## Task B · The statistics table, and the hole you filled  (3 marks)

| | |
|---|---|
| A **statistics table** over every usable numeric column — n, mean, median, mode, sd, IQR, min, max, skew, kurtosis — with **one line per column** saying which average you would quote and why | 1 |
| **The missingness mechanism.** For every column with blanks, evidence on whether the blanks are at random, and what that implies. Report the dependence you found with a number | 1 |
| **The imputation decision, priced.** For `hba1c_pct`, report what at least three strategies do to its mean, its sd and its correlation with `glucose_mgdl` — then choose one and justify it against the Ministry's audit figure below | 1 |

`edalib.stat_table()` produces the table and `centre_advice()` produces the
sentences. Producing them is not the mark; the mark is the columns where the
rule and your judgement disagree, and what you did there.

### The Ministry's claim, and the audit figure

The analyst's memo says **the drive's mean HbA1c is 6.65%**. That is exactly
what `df.hba1c_pct.mean()` returns once the `-1` codes are removed, and it is
not the drive's mean HbA1c.

The following year the Ministry re-tested a stratified sample of the patients
whose HbA1c had never been ordered, and established the drive's true figures:

> **mean 6.48%, sd 0.81.**

Your job is to say why the file's own mean is **0.17 points too high**, and
to choose a fill that gets closer to 6.48 without inventing anything.

### If your statistics are right, these come out

**The shape of the panel**

| Check | Expected |
|---|---|
| The five most right-skewed columns, in order | `crp_mgl` **3.36**, `income_household_pkr` **2.83**, `ferritin_ngml` **2.23**, `alt_u` **1.56**, `tsh_miu` **1.55** |
| `income_household_pkr`: mean / median | **828,022** / **622,250** — the mean is **1.33×** the median |
| `crp_mgl`: mean / median / skew | **3.08** / **2.28** / **3.36** |
| Columns `stat_table()` marks `median + IQR` under the `\|skew\| > 1` rule | **7** of 25 — `trig_mgdl`, `alt_u`, `ast_u`, `tsh_miu`, `crp_mgl`, `ferritin_ngml`, `income_household_pkr` |

**What leaving the codes in does**

| Column | With the code left in | With the code removed |
|---|---|---|
| mean `hba1c_pct` | **6.358** | **6.650** |
| mean `vitd_ngml` | **128.23** | **20.94** |
| mean `age_years` | **48.48** | **44.24** |

One hundred rows out of 9,300 move the vitamin-D mean by a factor of **six**.
That is the entire argument for Task A existing.

**The missingness mechanism — `hba1c_pct`**

| `glucose_mgdl` | Rows | Blank `hba1c_pct` | Blank % |
|---|---|---|---|
| under 100 | **4,108** | **1,897** | **46.2%** |
| 100 – 125 | **3,375** | **427** | **12.7%** |
| 126 and over | **1,817** | **57** | **3.1%** |

| Check | Expected |
|---|---|
| Mean `glucose_mgdl` where `hba1c_pct` is present / blank | **110.1** / **90.2** |
| `missingness_report()` verdict for `hba1c_pct` | **not MCAR**, and the column it depends most on is a glucose column |

The clinic ordered an HbA1c when the fasting glucose gave it a reason to.
So the patients with no HbA1c are the *healthy* ones, the mean over the rows
that have it is biased upward, and that bias is the 0.17 points.

**The imputation, priced**

| Strategy | mean | sd | `r` with `glucose_mgdl` |
|---|---|---|---|
| complete-case (**6,445** rows) | **6.650** | **0.796** | **+0.9085** |
| fill with the mean | **6.650** | **0.674** | **+0.7576** |
| fill with the median | **6.653** | **0.674** | **+0.7552** |
| regress on `glucose_mgdl` | **6.485** | **0.786** | **+0.9337** |
| **the Ministry's audit** | **6.48** | **0.81** | — |

Read that table as three separate findings, because it is:

- Mean-imputation **does not fix the bias**. It cannot: it fills 2,555 rows
  with the biased mean, so the mean comes out exactly where it started.
- Mean-imputation **destroys the spread**. The sd falls from 0.796 to 0.674,
  a **15%** cut, because 28% of the column is now one repeated number. Every
  correlation that column is in falls with it: **+0.909 to +0.758**, a sixth
  of the relationship, deleted by a one-line convenience.
- Regression-imputation uses the column the blanks depend on, and lands on
  **6.485 / 0.786** against an audited **6.48 / 0.81**. It is also the only
  one of the four that you have to *justify*, because it invents values from
  a model — so say what you assumed, and say that the inflated `r` of
  **+0.934** is an artefact of having drawn the filled points along the fit.

A student who mean-imputes and says nothing loses this mark. A student who
mean-imputes, reports the table above and says "this is the cost, and I am
accepting it because *X*" does not.

---

## Task C · The EDA figure set, and the reversal  (4 marks)

**Four figures**, each answering a different kind of question, each carrying
a one-line caption saying what decision it supports.

- One **distribution** — a histogram or a box plot, and whichever you pick,
  the figure must show what that choice hides. A histogram hides the bin
  width you chose; a box plot hides everything that is not a quartile.
- One **relationship** — a scatter, on a column pair you can defend.
- One **correlation structure** — the heatmap. 24 columns is 576 cells, which
  is more channel than one figure should spend; what you do about that is
  marked.
- One **map**, normalized, with the denominator named in words.

| | |
|---|---|
| Four different question types, the chart type fits each, and each caption names a decision | 1 |
| The craft rules hold — finding in the title, zero baseline on bars, no second y-axis, no rainbow colormap for a quantity, selective labels, source note, 300 dpi, and a palette that passes `vizlib.cvd_report()` | 1 |
| **The reversal is on a figure.** Not mentioned in a caption — drawn | 1 |
| The map is normalized, its denominator is named in words, and the raw-count counterfactual is stated with the districts it would have pointed at | 1 |

### The reversal — the memo's second claim

The memo says activity and cholesterol are positively correlated, and
proposes rewriting the patient leaflet.

| Group | n | mean `activity_score` | mean `chol_total_mgdl` | `r` |
|---|---|---|---|---|
| **Pooled** | **8,570** | 50.0 | 192.7 | **+0.2518** |
| Urban | 2,884 | 67.6 | 231.2 | **−0.7264** |
| Peri-urban | 2,840 | 50.2 | 192.2 | **−0.7510** |
| Rural | 2,846 | 32.1 | 153.9 | **−0.7419** |
| *n*-weighted within-group | | | | **−0.7397** |

(8,570, not 9,000, because `activity_score` has 444 blanks. Say so on the
figure — Week 3's rule about declaring a parameter covers "which rows".)

Every group is strongly negative. The pool is positive. Nothing is wrong
with any of those five numbers.

`edalib.pooled_vs_within()` returns the whole table and sets
`reversal=True`. The pooled `+0.25` is measuring `urban_rural`, which moves
both columns in the same direction between groups — and the reason it is a
*reversal* and not merely an attenuation is that the within-group effect
runs the other way.

**Draw it.** A single scatter coloured by `urban_rural`, with one fit line per
group and the pooled line on top of them, settles the memo in one figure and
is the third mark. If the leaflet goes out on the pooled number, the Ministry
will advise 57 million people to exercise less.

### The heatmap, and what it must not do

| Check | Expected |
|---|---|
| Numeric pairs with `\|r\| > 0.95` | **2** |
| `r(glucose_mgdl, glucose_mmol)` | **0.999999** |
| `r(chol_total_mgdl, ldl_calc_mgdl)` | **0.9655** |
| `r(sbp_mmhg, dbp_mmhg)` | **0.9232** |
| `r(glucose_mgdl, hba1c_pct)` | **0.9085** |
| `r(creatinine_mgdl, egfr)` | **−0.7683** |

Those are pandas' pairwise correlations on cleaned but **un-imputed** data.
If you median-filled `hba1c_pct` in Task B, `r(glucose_mgdl, hba1c_pct)`
comes out at **0.7552** instead of **0.9085**, and the count of pairs above
0.80 drops from **5** to **3**. Same file, same code, two different heatmaps.
Say which one you drew.

Three of those six pairs are **derived** against their own parent. A heatmap
that shows them without saying so tells the reader that two measurements
agree, when in fact one is the other divided by 18.0182. Decide whether
`glucose_mmol`, `ldl_calc_mgdl` and `egfr` belong on your heatmap at all,
and say which you decided and why. Either answer earns the mark; no answer
does not.

### The distribution, and what it hides

| Check | Expected |
|---|---|
| Skew of `crp_mgl` | **3.36** |
| `outlier_fences(crp_mgl)` — rows the **IQR** fence flags | **520** |
| … rows the **z** rule flags | **161** |
| … rows they agree on / IQR only / z only | **161** / **359** / **0** |
| `r(diagnosis, meds_dispensed)` | **+0.9204** — they disagree on **283** of 9,000 rows |
| `r(diagnosis, questionnaire_arm)` | **−0.0008** |

The last two rows are a free gift and you should take it: one of them is the
`after` column from the data dictionary and one is a randomised assignment.
Between them they tell you what a near-perfect correlation and a zero
correlation look like *in this file*, which is the calibration you need
before you believe anything in the middle.

### Prevalence, for the comparison figure

| `age_band` | n | Prevalence |
|---|---|---|
| 18-29 | 1,530 | **0.1275** |
| 30-44 | 3,135 | **0.1997** |
| 45-59 | 2,954 | **0.3077** |
| 60+ | 1,381 | **0.4352** |

### The map, and the counterfactual

| Check | Expected |
|---|---|
| `screened` / `diagnosed`, over the 24 districts | **2,953,788** / **766,027** |
| Pooled positive rate | **25.93%**, district range **18.40% – 35.16%** |
| `r(diagnosed, population)` | **+0.9766** |
| `r(positive rate, population)` | **−0.0592** |
| Top 3 districts by **count** | **D17, D09, D24** |
| Top 3 districts by **rate** | **D04, D07, D01** |
| Districts on **both** lists | **0** |

Zero. In Week 5 the count and rate maps shared one district; in Week 7 they
shared one; here they share none, and the count map is a population map at
**+0.977**. The Ministry is deciding where to put the next six clinics with
this figure. Name the three districts the count version takes them to, name
the three the rate version takes them to, and say which you are recommending
and on what denominator.

Note also that a mean of the 24 district rates is **not** the pooled rate.
That is Week 4's rule, and `18.40–35.16` against a pooled `25.93` is where
it bites.

---

## Task D · PCA: by hand, then on the file  (4 marks)

### D1 · The five-patient derivation  (1 mark)

`data/pca_five.csv` is five patients and two measurements, chosen so that
every number in the ten-step derivation comes out exact. Do all ten steps —
by hand, on paper or in a notebook, showing the arithmetic, **not** by
calling `PCA()` — then reproduce them with `edalib.pca_fit()` and with
`sklearn` and show that all three agree.

Every checkpoint is published. If one of yours does not match, you have found
your own error without needing a marker.

| Step | Quantity | Expected |
|---|---|---|
| — | `bmi`: mean, sd (`ddof=1`) | **28.0**, **3.162278** (= √10) |
| — | `sbp_mmhg`: mean, sd (`ddof=1`) | **126.0**, **6.324555** (= √40) |
| 1–2 | `z(bmi)` | **−1.26491, −0.63246, 0, +0.63246, +1.26491** |
| 1–2 | `z(sbp_mmhg)` | **−1.26491, 0, −0.63246, +0.63246, +1.26491** |
| 3 | The covariance matrix **S** of the standardised columns | **[[1.0, 0.9], [0.9, 1.0]]**, exactly |
| 4–6 | The eigenvalues λ₁, λ₂ | **1.9** and **0.1**, exactly |
| 7 | The eigenvectors **w₁**, **w₂** | **(0.707107, 0.707107)** and **(−0.707107, 0.707107)** — up to sign |
| 8 | Are they perpendicular? | **w₁ · w₂ = 0**. Say why that had to be true |
| 9 | The PC1 scores, in file order | **−1.78885, −0.44721, −0.44721, +0.89443, +1.78885** |
| 9 | The PC2 scores | **0, +0.44721, −0.44721, 0, 0** |
| 10 | Explained variance ratio | **0.95** and **0.05**, exactly |
| check | `var(PC1 scores, ddof=1)` and `var(PC2, ddof=1)` | **1.9** and **0.1** — the eigenvalues again |

Two sentences are required with it:

- λ₁ + λ₂ = **2**, which is also the number of columns. Say why.
- The standardised covariance matrix came out as **[[1, 0.9], [0.9, 1]]**,
  which is the correlation matrix. Say when those two are the same matrix,
  and what you would have got had you skipped step 2.

### D2 · The memo's third claim  (1 mark)

The memo says a PCA found that **95% of the variation in the panel is a
single factor**. Reproduce that result, then say what it is a fact about.

`edalib.scale_sensitivity()` runs it both ways in one call.

The reference run below is on the **9,000 cleaned rows with every blank
median-filled**, so that no row is dropped and the numbers are reproducible.
Running it on complete rows only (5,679 of 9,000) moves the standardised PC1
from 17.15% to 17.59%; it does not change anything that matters here.

| Check | Expected |
|---|---|
| PCA on the 31 numeric panel columns, **mean-centred only** — PC1 | **99.997%** of total variance |
| … `k` needed for 95% | **1** |
| … PC1's largest loading | **`income_household_pkr`, ±1.000** — the sign of a component is arbitrary in every implementation |
| `income_household_pkr`'s share of the raw total variance | **99.9968%** |
| Ratio of the largest raw variance to the smallest | **≈ 1.1 × 10¹³** (`income_household_pkr` / `creatinine_mgdl`) |
| PCA on the same 31 columns, **standardised** — PC1 / PC2 / PC3 | **17.15%** / **11.43%** / **10.80%** |
| … `k` needed for 80% / 90% / 95% | **15** / **20** / **23** of 31 |
| … PC1's three largest loadings | `glucose_mgdl` **+0.381**, `glucose_mmol` **+0.381**, `bmi` **+0.343** |

The memo is not lying. It ran PCA on a matrix in which one column was a
rupee figure with a standard deviation of 716,722 and another was a
creatinine concentration with a standard deviation of 0.22, and PCA
faithfully reported that the first one is where the variance is. The answer
is a true fact about the units of the spreadsheet and contains no information
about any patient.

Look also at the standardised PC1 loadings: `glucose_mgdl` and
`glucose_mmol` at **+0.381** each. The same measurement, voting twice,
because it is in the file twice.

### D3 · PCA on the panel, done properly  (2 marks)

Drop the derived twins and whatever you decided in Task A to exclude, keep
the measured panel, standardise, and run it.

| | |
|---|---|
| A **scree plot** with the cumulative line, both candidate `k`s marked, and the one you chose stated **on the figure** with its rule | 1 |
| A **loading table** for PC1–PC4 and a five-word name for each, plus a 2-D score scatter of PC1 against PC2 with a caption that does not over-read it | 1 |

The reference run below drops the three derived columns (`glucose_mmol`,
`ldl_calc_mgdl`, `egfr`) and the four instrument/income nuisance columns,
leaving **24**. Your set may differ; say which you kept.

| Check | Expected |
|---|---|
| Columns in / out | **31** → **24** |
| Scree, PC1…PC10 (% of variance) | **17.9, 14.0, 12.2, 8.6, 4.9, 4.3, 3.7, 3.6, 3.3, 2.9** |
| Cumulative, PC1…PC5 | **17.9, 31.9, 44.1, 52.7, 57.7** |
| `k` for 80% / 90% / 95% | **12** / **17** / **19** of 24 |
| The elbow — first differences of the first six | **4.0, 1.8, 3.6, 3.7, 0.6, 0.6** |

The elbow and the variance target give **different answers**, and the gap is
large enough that you have to pick: **k = 4** keeps 53% of the variance,
**k = 19** keeps 95% and discards five columns out of twenty-four, which is
not a reduction. Both rules are from the lecture. Name the one you used, say
what the other one would have given you, and say why you preferred yours.
Task E then measures which of them a model actually wanted.

| Component | % | Its five largest loadings | A name |
|---|---|---|---|
| **PC1** | 17.9 | `glucose_mgdl` +0.41, `bmi` +0.38, `trig_mgdl` +0.36, `hdl_mgdl` **−0.35**, `hba1c_pct` +0.35 | yours |
| **PC2** | 14.0 | `vitd_ngml` +0.44, `hb_gdl` +0.43, `platelets_k` +0.42, `ferritin_ngml` +0.42, `albumin_gdl` +0.37 | yours |
| **PC3** | 12.2 | `creatinine_mgdl` +0.47, `ast_u` +0.46, `alt_u` +0.38, `potassium_mmol` +0.27, `wbc_k` +0.27 | yours |
| **PC4** | 8.6 | `dbp_mmhg` +0.59, `sbp_mmhg` +0.56, `pulse_bpm` +0.40, `age_years` +0.24, `trig_mgdl` −0.15 | yours |

The signs may be mirrored in your run — an eigenvector and its negative are
the same axis, so `sklearn` and `edalib.pca_fit()` disagree about them freely.
What must match is each component's *pattern*: which columns are large, and
which of them disagree with the rest.

Four components, four clinically coherent groups, and PCA was never told
that any of those columns were related — which is the point of the exercise
and is what your captions should say. Note the sign on `hdl_mgdl` in PC1: a
negative loading is not a small loading, and a caption that calls PC1 "the
metabolic component" has to account for the one column that goes the other
way.

---

## Task E · Reduce, select, and report an honest number  (3 marks)

| | |
|---|---|
| **The column that must not be there.** Find the `after` column, show what it does to a model's score, and remove it. One paragraph | 1 |
| **Selection against extraction**, compared on this file with numbers, and a stated recommendation for the Ministry | 1 |
| **The memo's fourth claim, refuted with a measurement** — `honest_vs_leaked()`, the gap, and the three sentences below | 1 |

Task E needs `scikit-learn`. Tasks A–D do not.

### E1 · The column that must not be there

| Check | Expected |
|---|---|
| Majority-class baseline accuracy | **0.7410** |
| `meds_dispensed` **alone**, 5-fold CV accuracy | **0.9686** |
| The 24 core columns, logistic regression, 5-fold CV | accuracy **0.8707**, AUC **0.9260** |
| The 24 core columns **plus** `meds_dispensed` | accuracy **0.9753**, AUC **0.9938** |

A single 0/1 column beats the entire lab panel, which is the signature of a
column that was recorded *after* the thing you are predicting. A model at
0.975 that includes it is not a screening model — it is a statement that the
pharmacy and the clinician agreed, which the Ministry already knew. Say what
the model is for, and say why a column with an AUC of 0.994 is the most
dangerous column in the file rather than the best one.

### E2 · Selection against extraction

Run both families on the same cleaned columns and the same folds.

| Method | Check | Expected |
|---|---|---|
| `VarianceThreshold(0.01)` on **standardised** data | columns dropped | **0** of 31 — every standardised variance is 1 |
| `VarianceThreshold(0.01)` on **raw** data | columns dropped | **1** (`consent_flag`, variance **0.000666**) |
| Correlation filter at `\|r\| > 0.95` | columns with a partner | `glucose_mgdl`, `glucose_mmol`, `chol_total_mgdl`, `ldl_calc_mgdl` |
| `SelectKBest(f_classif, k=10)` | what it keeps | `bmi`, `sbp_mmhg`, `dbp_mmhg`, `glucose_mgdl`, `glucose_mmol`, `hba1c_pct`, `hdl_mgdl`, `trig_mgdl`, `crp_mgl`, `age_years` |

Two findings are sitting in that table and both are worth saying out loud:

- `VarianceThreshold` is a **unit trap**. On standardised data it can never
  drop anything; on raw data it drops whichever column happens to be written
  in small numbers. Use `edalib.constant_columns()`, which is scale-free, or
  state your threshold's units.
- `SelectKBest` happily keeps **both** glucose columns, because it scores
  every column on its own and they score identically. A filter cannot see
  redundancy. That is the one job selection cannot do and extraction can.

Then the scores, all 5-fold stratified CV on the 24 core columns:

| Model | Accuracy | AUC |
|---|---|---|
| All 24 columns | **0.8707** | **0.9260** |
| `SelectKBest(k=10)` | **0.8708** | **0.9264** |
| LDA, 1 component | **0.8701** | **0.9242** |
| PCA, k = 2 | **0.8360** | **0.8854** |
| PCA, k = 4 *(the elbow)* | **0.8537** | **0.9053** |
| PCA, k = 6 | **0.8613** | **0.9178** |
| PCA, k = 10 | **0.8656** | **0.9183** |
| PCA, k = 19 *(the 95% rule)* | **0.8686** | **0.9226** |
| PCA, k = 24 | **0.8708** | **0.9260** |

Four things to get out of that table, and your recommendation should turn on
at least two of them:

- **The 95% rule is not free and not best.** `k = 19` scores **0.8686** —
  below `SelectKBest`'s ten real columns, having thrown away interpretability
  to keep nineteen axes nobody can name.
- **The elbow was a better buy than the rule.** `k = 4` gets **0.8537** —
  98% of the full-model accuracy from **4** numbers instead of 24.
- **LDA gets there in one component.** Two classes, so LDA can produce
  exactly **one** discriminant, and that single number scores **0.8701**:
  within 0.001 of all 24 columns. PCA asks where the data is most spread
  out; LDA asks where the classes are most separated, and here the second
  question was the right one.
- **Selection won on this file, and that is not a general result.** It won
  because 24 interpretable clinical columns are what the Ministry can act on
  and because the structure is nearly linear. Say what would have to be true
  for extraction to win instead.

t-SNE, if you run it, is for looking at and nothing else. If you put a
t-SNE plot in your submission it must carry all four warnings, and one of
them has to be a number:

| Check | Expected |
|---|---|
| `distance_fidelity()`, PCA 2-D against the 24-D data | Spearman **+0.695** |
| … t-SNE at perplexity 5 / 30 / 50 | **+0.479** / **+0.546** / **+0.528** |
| … two t-SNE runs, same perplexity, different seed | **+0.977** between the two embeddings |
| … t-SNE of **1,200 × 24 pure Gaussian noise** | **+0.259**, and it still draws tidy blobs |

That last row is the one to take seriously. t-SNE produces a clustered
picture from data that has no clusters at all, so "the t-SNE shows four
groups" is not evidence of four groups.

### E3 · The memo's fourth claim

The memo reports **66% accuracy predicting `questionnaire_arm`** on the
pilot cohort and concludes the randomisation was uneven.

`questionnaire_arm` was assigned by the registry's random number generator
at check-in. It is independent of every other column in the file by
construction — `r(diagnosis, questionnaire_arm) = −0.0008` — so the correct
accuracy is chance, and any method that beats chance has measured itself.

Reproduce the 66%, then reproduce the honest number.

**The specified configuration**, so your numbers match these:

- the **pilot** cohort only, after cleaning: `cohort == "pilot"` → **200 rows**
- the **31** numeric panel columns, median-filled
- expanded to all **496** pairwise products
  (`PolynomialFeatures(2, interaction_only=True)`)
- `SelectKBest(f_classif, k=10)`, then `LogisticRegression`
- `StratifiedKFold(5, shuffle=True)`, averaged over `random_state` 0–9

| Check | Expected |
|---|---|
| Pilot rows, arm balance | **200**: **105** / **95** |
| Majority-class rate, i.e. chance | **0.5250** |
| Columns in → expanded | **31** → **496** |
| **Honest** — every step inside the pipeline | **0.5275** (sd **0.0372**) |
| **Leaked** — scaled and selected on all 200 rows first | **0.6610** (sd **0.0195**) |
| **The gap** | **+0.1335** |
| The same without the interaction expansion, `k = 8` | honest **0.4845**, leaked **0.5580**, gap **+0.0735** |

The honest number is **0.5275** against a chance rate of **0.5250**. It is
chance, to three decimal places, which is the correct answer and is what the
memo should have said.

`edalib.honest_vs_leaked()` runs both. Three sentences are required:

1. **Where the 13 points came from.** Nothing in those 200 patients predicts
   the arm. Say, mechanically, what `SelectKBest` did when it was shown all
   200 labels, and why picking the best 10 of 496 noise columns guarantees a
   number above chance on the rows it picked them from.
2. **Why the gap shrinks as the data grows.** Run the same configuration on
   the full 9,000 rows: the gap falls to roughly **a fifth** of what it is at
   200. Say why — and then say the uncomfortable part, which is that leakage
   is largest exactly when the sample is smallest, which is exactly when you
   most want to believe your number. (It does not reach zero, and Task F3 is
   about the shape of that curve.)
3. **What it would have taken to catch this by reading the code.** The
   leaked version is three lines shorter and reads better. Say what you would
   look for in a colleague's script, and name the one structural habit that
   makes the mistake impossible rather than merely unlikely.

One honest paragraph on your *own* Tasks B–D is also required here, and it
is marked: **every fill, scale, drop, selection and PCA fit you performed in
Tasks A–D was fitted on all 9,000 rows.** Say which of them would have to
move inside a pipeline if the Ministry asked you to predict `diagnosis`
tomorrow, and which are fine as they are because they were only ever
descriptive. There is a real distinction there and the mark is for drawing
it, not for apologising.

---

## Task F · Bonus  (5 marks, reported separately)

Pick **one**.

**F1 — Do it again on real wide data.** Find a real dataset with at least 20
numeric columns and at least 500 rows — UCI, a Kaggle clinical or sensor
set, NEPRA, PBS, WHO, your FYP data — and run the same pipeline: audit,
missingness mechanism, imputation priced, statistics table, four figures,
PCA with a justified `k`. Cite the source and the date you downloaded it. One
defect you found in the real file, named and evidenced, is worth more than a
pretty scree plot.

**F2 — Break your own PCA.** Take your Task D3 pipeline and establish, with
measurements, how much it takes to change the answer. Vary one thing at a
time and report `k`, PC1's share and PC1's top three loadings for each:
(a) your imputation strategy, (b) standardising against not, (c) keeping the
derived twins against dropping them, (d) dropping the 5% most extreme rows
on PC1. Then say which single decision moved the answer most, and what that
means for how a PCA result should be reported.

**F3 — The leak, as a curve.** Run `honest_vs_leaked()` at n = 100, 200, 400,
800, 1,600, 3,200 and 9,000 on `questionnaire_arm`, and plot honest and
leaked against n with the gap shaded. Then do the same for `diagnosis`, where
there is real signal. Explain, in one paragraph with both curves on one
figure, why the gap collapses with n in one case and was never large in the
other — and what the two curves together say about reading a published
accuracy from a small study.

| | |
|---|---|
| It works, and it is your own | 3 |
| The citation and the named defect, or the varied decisions with their measurements, or both curves with the paragraph | 2 |

---

## Setup & hygiene  (2 marks)

| | |
|---|---|
| The submitted folder has the structure below, with the names below; every script runs from a clean checkout with no absolute path from your machine, and a stated random seed wherever anything is random | 1 |
| `requirements.txt` naming the libraries and versions you used, and a `README.md` of ten lines: what you ran, in what order, and what it writes. Cleaned data is **written by your script**, never edited by hand, and the raw files are unmodified | 1 |

---

## What you hand in

One ZIP.

```
README.md                 ten lines: what to run, in what order
requirements.txt          the libraries and versions you used
partA_process.py          raw -> audit -> clean/
partA_audit.txt           the printed audit
partA_decisions.md        what, how detected, rule, rows/columns affected
clean/                    written by partA_process.py
partB_stats.py            + partB_stats.csv, partB_imputation.md
partC_figures.py          + partC_1.png .. partC_4.png
partD_pca_byhand.md       or .ipynb — the ten steps, with the arithmetic
partD_pca.py              + partD_scree.png, partD_scores.png, partD_loadings.md
partE_reduce.py           + partE_note.md
partF_*                   bonus, optional
```

Do not re-commit the files in `data/` — they are unchanged, and that is the
point. All data in this folder is synthetic and generated for CDB601220.

---

## Automatic deductions

Everything on Week 7's list still applies. In full, and with this week's
additions at the bottom:

- a hand-edited CSV, or a cleaning step done outside the script
- a row dropped with no rule and no count
- a date column parsed with a format that silently reinterprets part of the
  file
- an operator code (`-1`, `-9`, `999`, `9999`, `0`, `N/A`) treated as a number
- a mean of percentages passed off as a rate
- parts that are not mutually exclusive drawn as one whole
- a count mapped to colour over an area, or a legend title with no
  denominator
- class breaks not printed, or a rainbow colormap for a quantity
- a truncated bar axis, a second y-axis, or a palette that fails
  `vizlib.cvd_report()`
- `plt.plot()` / `plt.scatter()` instead of `ax` methods
- an export below 300 dpi, or a figure with no source note
- a join whose unmatched rows were never counted
- any parameter that changed the picture and was not declared
- one visual channel carrying two different variables across a figure
- **a column dropped with no reason, or kept with no check**
- **a blank filled with no statement of the strategy, or a strategy chosen
  with no statement of what it cost**
- **a mean quoted for a column whose skew is past ±1, with no median beside it**
- **a derived column reported as independent evidence, or counted twice in
  a correlation matrix, a part-to-whole or a PCA**
- **a column recorded after the outcome used to predict that outcome**
- **PCA run on unstandardised columns in different units**
- **`k` chosen with no rule stated, or a scree plot with no `k` on it**
- **a component interpreted without its loadings**
- **distances or cluster sizes read off a t-SNE or UMAP plot**
- **any model score reported from a pipeline in which a scaler, an imputer, a
  selector or a PCA was fitted outside the cross-validation**
- **a model accuracy reported with no baseline beside it**

---

## Readings

- **Tukey (1977)**, *Exploratory Data Analysis*, Ch. 1–2. The book that named
  the subject, and still the best argument for Task C.
- **McKinney (2022)**, *Python for Data Analysis*, 3rd ed., Ch. 7–8 — cleaning
  and preparation. Task A in book form.
- **Géron (2022)**, *Hands-On Machine Learning*, 3rd ed., Ch. 2 (pipelines)
  and Ch. 8 (dimensionality reduction). Ch. 2's pipeline section is Task E.
- **Little & Rubin**, *Statistical Analysis with Missing Data* — the first
  chapter only, for MCAR / MAR / MNAR in the authors' own words. Task B.
- **Wattenberg, Viégas & Johnson (2016)**, *How to Use t-SNE Effectively*,
  distill.pub/2016/misread-tsne. Ten interactive minutes, and it will change
  how you read every embedding you ever see again.
- **scikit-learn user guide** 6.3 (preprocessing), 6.4 (imputation),
  1.13 (feature selection), 2.5 (decomposition), 3.1 (cross-validation).
- **`edalib`'s docstrings** — `missingness_report`, `imputation_effect`,
  `pooled_vs_within`, `scale_sensitivity` and `honest_vs_leaked` are four
  lines each and are most of Tasks A, B, C, D and E.
- **Week 7's `TASKS.md`**, the `rate_decomposition` section. Task C is the
  same failure, seen through a scatter plot instead of a KPI tile.

---

## One sentence to leave with

A figure can be checked by looking at it; a processed dataset cannot — so
every decision you made between the raw file and the figure has to be
written down, priced, and defensible to someone who will never see the file.
