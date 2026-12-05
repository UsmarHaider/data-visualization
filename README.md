# Data Visualization

Course repository — lecture notebooks, datasets and assignments.

Every lecture is a single Jupyter notebook that runs top to bottom on real, downloaded data. Notebooks are
committed **with their outputs**, so you can read the whole lecture on GitHub without running anything.

---

## Contents

| Week | Topic | Material |
|---|---|---|
| **1** | Why visualization, and choosing the right chart | [`week1/`](week1/) |
| **2** | Visual perception — preattentive attributes, Gestalt, cognitive load | [`week2/`](week2/) |
| **3** | Matplotlib & Seaborn — building figures, and nine charts that are wrong | [`week3/`](week3/) |
| **4** | Time-series, proportions & hierarchies — windows, shares and treemaps | [`week4/`](week4/) |
| **5** | Multivariate data & geospatial — channels, parallel coordinates, choropleths | [`week5/`](week5/) |
| **6** | **Class task** — the integration checkpoint: process an unchecked dataset, then visualize it | [`week6/`](week6/) |
| **7** | **The dashboard** — one screen, six weeks: interaction, drill-down and the aggregate that lies | [`week7/`](week7/) |
| **8** | **The wide file** — preprocessing, EDA & dimensionality reduction: 48 columns, the hole you filled and the leak | [`week8/`](week8/) |

More weeks will be added here as the course runs.

---

## Quick start

```bash
git clone https://github.com/UsmarHaider/data-visualization.git
cd data-visualization

# Lecture
cd week1
python3 download_data.py
jupyter notebook week1_visualization.ipynb

# Week 1 assignments
cd assignments
python3 download_assignment_data.py

# Week 2 assignments
cd ../../week2/assignments
python3 download_assignment_data.py

# Week 3 assignments — data is already committed, nothing to download
cd ../../week3/assignments
python3 vizlib.py          # self-check that the toolkit runs

# Week 4 assignments — also committed, nothing to download
cd ../../week4/assignments
python3 tslib.py           # self-check that the toolkit runs

# Week 5 assignments — committed too, and no GIS install needed
cd ../../week5/assignments
python3 geolib.py          # self-check that the toolkit runs

# Week 6 class task — same three toolkits, one new dataset
cd ../../week6/assignments
python3 selfcheck.py       # self-check that the toolkits and the data load

# Week 7 — the same three toolkits, plus one new one
cd ../../week7/assignments
python3 selfcheck.py       # self-check that the toolkits and the data load
python3 dashlib.py         # self-test this week's new toolkit

# Week 8 — the wide file; scikit-learn needed for Task E only
cd ../../week8/assignments
python3 selfcheck.py       # self-check that the toolkits and the data load
python3 edalib.py          # self-test this week's new toolkit
```

**Requirements:** Python 3.9+, and:

```bash
pip install pandas numpy matplotlib seaborn scipy statsmodels squarify scikit-learn jupyter ipykernel
```

> Plotly is **optional**, everywhere it appears. Week 7's interactive task can
> be done entirely in matplotlib with `dashlib.LinkedBrush`, for the same
> reason `tslib` ships its own treemap and `geolib` needs no GIS stack.

> **scikit-learn** is needed only for Week 8's Task E. `edalib.pca_fit()` is
> six lines of numpy and matches `sklearn.decomposition.PCA` to 1e-8, so
> Week 8's Tasks A–D run without it — the same reason Plotly is optional.

> No data files are committed that you cannot re-download. Each folder has a `download_*.py` script that
> fetches its datasets from public sources, so the repository stays reproducible. Week 2 additionally
> *generates* three perception stimulus files from a fixed seed (`SEED = 42`), so every student gets
> identical stimuli.

---

## Week 1 — Why visualization, and choosing the right chart

### The lecture — [`week1/week1_visualization.ipynb`](week1/week1_visualization.ipynb)

| Part | Topic | What it covers |
|---|---|---|
| 1 | **Why visualize?** | Anscombe's quartet — four datasets with identical mean, standard deviation, correlation (0.816) and regression line, which look nothing alike when plotted |
| 2 | Meet the data | Shape, data types, and a missing-value audit of the Titanic passenger list |
| 3 | Processing | Cleaning, readable labels, derived columns, and aggregating down to small tidy tables |
| 4 | **Choosing the right chart** | One section per question type — the question chooses the chart, not your taste |
| 5 | **One chart, one message** | A deliberately broken chart, dissected, then rebuilt |
| 6 | Takeaways | The craft rules, plus four exercises |

### Datasets used in the lecture

| File | Rows | Why it's there |
|---|---|---|
| `week1/data/anscombe.csv` | 44 | Anscombe's quartet (1973) — the proof that statistics alone are not enough |
| `week1/data/titanic.csv` | 891 | Real Titanic passengers — categories, numbers, groups and genuine missing values |

### The chart-choice reference from Part 4

| Your question | The data's job | Use |
|---|---|---|
| Which category is biggest? | comparison | **Bar chart** |
| How does it change across an ordered scale? | trend | **Line chart** |
| How is one variable spread out? | distribution | **Histogram** |
| Do two numbers move together? | relationship | **Scatter plot** |
| How does a whole split up? | composition | **Stacked bar** (rarely a pie) |
| Two categories at once? | two-way comparison | **Grouped bar** — but this is the ceiling |

### Charts — [`week1/charts/`](week1/charts/)

All nine are exported as PNGs, ready to drop into slides.

| File | What it teaches |
|---|---|
| `01_why_visualize_anscombe.png` | Why summary statistics are not enough |
| `02_bar_class.png` | Comparison → bar; title the finding; zero baseline |
| `03_line_age.png` | Trend → line; an ordered axis need not be time |
| `04_histogram_age.png` | Distribution → histogram; a bar chart is not a histogram |
| `05_scatter_age_fare.png` | Relationship → scatter; "no relationship" is still an answer |
| `06_pie_vs_stacked_bar.png` | Composition → why a bar beats a pie |
| `07_grouped_bar_class_sex.png` | Two categories at once, and why that is the ceiling |
| `08_messy_bad_example.png` | **Anti-example** — 29 bars, rainbow palette, dual y-axis, no message |
| `09_clear_one_message.png` | The fix — one question, grey for context, colour for the message |

> Charts `08` and `09` are designed to sit side by side on one slide. That pairing is the core of Part 5.

### The assignments — [`week1/assignments/TASKS.md`](week1/assignments/TASKS.md)

Five datasets, five tasks. None of them is the Titanic set used in the lecture, so nothing can be copied
across. Between them they require every chart type from Part 4.

| Task | Dataset | Rows | Practises |
|---|---|---|---|
| 1 | `datasaurus.csv` | 1,846 | **Why visualize** — 13 datasets with near-identical statistics and wildly different shapes |
| 2 | `gapminder.csv` | 1,704 | **Trends and the spaghetti problem** — 142 countries × 12 years; build the mess, then fix it two ways |
| 3 | `penguins.csv` | 344 | **Distributions and relationships** — plus a real Simpson's paradox to discover |
| 4 | `mpg.csv` | 398 | **Chart choice** — five questions, five different charts, each justified |
| 5 | `flights.csv` | 144 | **Time series** — separating a trend from a seasonal cycle |

Each task asks for the chart *and* a written justification of the chart type. The marking guide is at the
bottom of `TASKS.md`.

---

## The rules students are held to

Taken from the lecture and applied to every submitted chart:

- **Title the finding, not the subject.** "1st class survived 3× more often" beats "Survival by class".
- **Bars start at zero.** The bar's length *is* the value, so a cut axis is a lie told with geometry.
- **Never use two y-axes.** Two measures means two charts.
- **Colour must mean something.** If it is decoration, remove it.
- **Grey is a colour.** Mute the context, spend your one bright colour on the message.
- **Sort unordered categories by value.** Ordered ones keep their natural order.
- **Label selectively.** Label every point and you have rebuilt the table.
- **Declare missing data on the chart**, not in a footnote nobody reads.
- **Use a colour-blind-safe palette.** Roughly 1 in 12 men cannot read a red/green chart.

---

## Notes for anyone reusing this material

- The notebook sets a **house style** once in its setup cell — a fixed eight-hue categorical palette chosen
  so that adjacent colours stay distinguishable under colour vision deficiency, plus recessive grid lines and
  no chart border. Every chart inherits it. Change it in one place to re-theme the whole lecture.
- Chart `08` is **deliberately bad** and is labelled as such in the code. Do not lift it as an example of
  good practice.
- Hidden in chart `08` is a second lesson worth pointing out in class: its first bar reads 0% survival for
  first-class female children, a group containing **exactly one passenger**, drawn at the same visual weight
  as a group of 43. Slice data finely enough and you chart noise as though it were a finding.

---

## Week 2 — Visual perception

**CLO1 — Identify how the human brain processes visual information.**

Week 2 is assignment-only: five tasks in [`week2/assignments/TASKS.md`](week2/assignments/TASKS.md).

| Task | Topic | Data |
|---|---|---|
| 1 | Preattentive attributes and visual search | `stimuli_search.csv` |
| 2 | Gestalt principles of grouping | `stimuli_gestalt.csv` |
| 3 | Cognitive load and the data-ink ratio | `car_crashes.csv`, `tips.csv` |
| 4 | Channel effectiveness, measured | `channel_trials.csv`, `iris.csv` |
| 5 | Capstone — redesign one chart for the human visual system | `gapminder.csv` or `diamonds.csv` |

### What makes this week different

Three of the five tasks ask the student to **run a small experiment on a real person** — timing a visual
search, counting perceived groups, or estimating a ratio from a single encoded channel. Perception is a claim
about how a brain behaves, so the brief treats it as something to measure rather than recite. Results that
disagree with the textbook ranking score full marks when they are reported honestly and explained.

### Generated stimuli

Preattentive search and Gestalt grouping cannot be demonstrated on an ordinary dataset: they need displays
where exactly one feature varies at a time. `download_assignment_data.py` therefore downloads five public
datasets **and generates three stimulus files** with a fixed seed:

| File | Rows | What it holds |
|---|---|---|
| `stimuli_search.csv` | 2,430 | 90 trials across colour, shape and conjunction conditions at five set sizes |
| `stimuli_gestalt.csv` | 284 | Six panels, one per Gestalt principle, built so connection fights proximity and similarity |
| `channel_trials.csv` | 30 | 5 channels × 6 true ratios, with blank columns for a reader's estimates |

The `conjunction` condition is the centre of the week: the target is the only red circle, and every
distractor is either a red square or a blue circle — so each one shares exactly one feature with the target.
Search time stays flat as the display grows in the colour and shape conditions, and rises in the conjunction
condition. Task 1 makes the student measure that slope themselves.

Full briefs, the rules and the marking guide are in
[`week2/assignments/TASKS.md`](week2/assignments/TASKS.md).

---

## Week 3 — Matplotlib & Seaborn

**CLO1 — Use Python for basic static chart generation.**
**CLO2 — Create statistical charts for data exploration.**

Week 3 is assignment-only: five parts in
[`week3/assignments/TASKS.md`](week3/assignments/TASKS.md), plus a bonus that
rebuilds the Week 1 perception experiment in code.

| Part | Topic | Marks |
|---|---|---|
| A | Rebuild nine charts that are wrong, then take them apart | 36 |
| B | Lie Factor, computed in Python instead of measured with a ruler | 15 |
| C | Prove a palette is colour-blind safe, with the failure shown | 9 |
| D | **Hands-on:** the 2×2 clinical review figure, exported at 300 dpi | 25 |
| E | One page of written justification, including the ethics clause | 15 |
| bonus | Week 1's preattentive experiment, rebuilt and run on five people | 5 |

### What makes this week different

Students are not handed nine finished charts. They get nine **published claims
and the recipe each analyst followed**, and rebuild every chart themselves
before diagnosing it — which turns Part A from a reading exercise into a
Lecture 5 one. Each case carries a self-check number so they know the rebuild
is faithful.

Every one of those charts is **arithmetically correct**. Nothing has been
fiddled. They are still all wrong — and in most of them the obvious objection
(*"correlation is not causation"*, *"the axis is truncated"*, *"n is too
small"*) is either irrelevant or ruled out by the recipe itself.

Scepticism is cheap and generic. The marks are for naming the mechanism and
proving it from the data, which means opening the CSV and computing something.
Three of the nine cases hand the student a column that is **not on the chart**,
specifically so a plausible hypothesis can be tested and rejected.

Between them the nine cases cover the main ways a chart can be arithmetically
correct and still wrong: a third variable that reverses a comparison, a
denominator that moves, data that goes missing in a pattern, summary statistics
that do not constrain shape, a screening matrix read as a result, an axis
convention that manufactures an event, and parameters that quietly decide what
a distribution looks like.

Which case is which is not stated anywhere a student can read. Finding that
out is the assignment.

### The toolkit — [`week3/assignments/vizlib.py`](week3/assignments/vizlib.py)

Short enough to read in one sitting, and students are expected to:

| Function | What it does |
|---|---|
| `lie_factor(...)` | Tufte's Lie Factor, with the `ink_dimension` argument that is the whole of two cases |
| `simulate_cvd(...)` | Machado (2009) matrices in linear RGB — takes hex codes **or** a rendered figure |
| `delta_e` / `worst_pair` | Perceptual distance in OKLab, so "is this palette safe" is a number |
| `match_stats(...)` | Forces a dataset to exact mean, SD and r while keeping its shape |

`python3 vizlib.py` self-tests. Its worked Lie Factor examples are deliberately
**not** the ones in the Part B audit.

### The palette

A three-slot Okabe–Ito subset: `#0072B2` · `#D55E00` · `#009E73`. It passes
every check on a light surface with **all pairs** compared — worst ΔE 11.0
under deuteranopia, 18.7 under normal vision, all three above 3:1 contrast.

A fourth hue (`#CC79A7`) is provided for the cases that need one. It drops the
CVD margin to ΔE 7.5, so any chart using it must carry direct labels or a table
view. Part C makes students find that themselves rather than take it on trust.

### Teacher material

Model answers, the generator scripts and the reveal figures are **not** in this
repository. `.gitignore` blocks `*TEACHER*`, `*_KEY*`, `*ANSWER*`, `solution/`,
`make_task.py`, `reveals.py` and `teacher_key.py` from ever being committed here.

---

## Week 4 — Time-series, proportions & hierarchies

Full brief in [`week4/assignments/TASKS.md`](week4/assignments/TASKS.md);
week notes in [`week4/README.md`](week4/README.md).

| Lecture | Topic | Outcome | CLO |
|---|---|---|---|
| **L7** | Time series — resolution, gaps, baselines, rolling means, decomposition | Design time-series visualizations that expose trend, seasonality and cycles | CLO2 |
| **L8** | Proportions and hierarchies — pie vs bar, stacked forms, treemaps, sunbursts | Compare part-to-whole strategies and construct hierarchical visualizations | CLO2 |

| Part | Covers | Marks |
|---|---|---|
| A | Rebuild nine charts, then diagnose them | 36 |
| B | Smoothing, windows and panel shape, computed | 15 |
| C | Part-to-whole legality, and the pie-ranking experiment | 9 |
| D | **Hands-on:** the 2x2 e-commerce review figure at 300 dpi | 25 |
| E | One page of written justification, with the window clause | 15 |
| F | *Bonus, marked separately* — Week 1's `flights.csv` task, on data students find | 5 |

### What makes this week different

Week 3's nine charts were broken by a **drawing** decision, so they could be
found by looking. Week 4's nine are broken **before any drawing happens** — by
a parse, a resample, a rolling window, a denominator. The only way in is to
open the file and compute something.

One mechanism per deck idea: a date column sorted as text; plotting by row
number so unrecorded days vanish; a *level* resampled with `sum()`; a trailing
mean's turn arriving half a window late; a window that starts at the seasonal
peak; an incomplete final period; volatility leaking up through a stacked
area's moving baseline; parts that are not exclusive; and a rising share of a
falling total.

Two of the nine are *incomplete* rather than wrong — the redesign is the same
chart with something else beside it, which is the argument of Lecture 8.

### The toolkit — [`week4/assignments/tslib.py`](week4/assignments/tslib.py)

`tslib` **imports Week 3's `vizlib` unchanged** rather than reimplementing it,
so a Week 4 figure inherits the Week 3 palette and export rules by
construction.

| Function | What it does |
|---|---|
| `audit_index(...)` | Slide 10's six checks in one call — dtype, sort order, duplicates, gaps, partial tail |
| `window_report(...)` | What each rolling window costs: variation removed, periods lost |
| `lag_at_turn(...)` | How late a trailing mean finds a turning point, against the half-window |
| `banked_figsize(...)` | Cleveland's banking-to-45&deg; rule, computed instead of guessed |
| `exclusivity_check(...)` | Slide 32's first test, before any share is drawn |
| `rollup_other(...)` | An `Other` bucket that hands back a note declaring what it hides |
| `treemap` / `sunburst` / `cycle_plot` | Three hierarchy and seasonality marks, matplotlib only |

`python3 tslib.py` self-tests, including an assertion that the measured
trailing-mean lag matches the half-window.

### Carried forward

Week 1's open `flights.csv` question — *is the seasonality growing, or is the
business?* — becomes Part F, on data students source themselves. Week 2's
channel ranking does triple duty: it is why bars beat pies in Part C and why a
treemap must print its values in Part D. Week 3's parameter-declaration and
row-removal rules extend to the window length and the `Other` bucket.

`TASKS.md` opens with a table mapping every Week 1-3 idea to where it returns.

### Plotly is optional

`px.treemap`, `px.sunburst` and `px.icicle` are previewed in the deck and
arrive properly in Week 6, when they become interactive. Everything in Week 4
is markable in matplotlib, so nobody is blocked on an install.

---

## Week 5 — Multivariate data & geospatial visualization

Full brief in [`week5/assignments/TASKS.md`](week5/assignments/TASKS.md);
week notes in [`week5/README.md`](week5/README.md).

| Part | Covers | Marks |
|---|---|---|
| A | Rebuild nine charts, then diagnose them | 36 |
| B | The five channel and spatial decisions, computed | 15 |
| C | The two-map activity, run on five real readers | 9 |
| D | The three health figures — bubble, parallel coordinates, choropleth | 25 |
| E | One page of written justification | 15 |
| F | *Bonus, separate* — a normalized map on data you find | 5 |

### What is different this week

Week 3's nine broken charts were broken by a **drawing** decision and you
could find them by looking. Week 4's nine were broken **upstream of the
pixels** — a parse, a resample, a window, a denominator.

Week 5's nine are broken by **the encoding or the geography**. The arithmetic
is right, the parse is right, and six of the nine would pass a design review.
The lie is in which channel carried which variable, or in which boundaries
were used to carve the land up — a radius standing in for an area, five
quantile classes painted over a 7% spread, a hotspot that is nine cases in
22,000 people, or a count map that correlates with population at **+0.986**.

### The toolkit — [`week5/assignments/geolib.py`](week5/assignments/geolib.py)

Built on `vizlib` the same way `tslib` is, so a Week 5 figure inherits the
Week 3 palette and export rules by construction. It carries the projections,
an exact Jenks classifier, polygon drawing, parallel coordinates with
brushing, and Poisson funnel limits.

**It needs no GIS stack.** Boundaries ship as plain GeoJSON and are read with
the standard-library `json` module, so nobody is blocked on a `geopandas`
install — the same reason `tslib` shipped its own treemap. Students who have
`geopandas` and `mapclassify` may use them instead and say so.

### Carried forward

Week 2's channel ranking stops being a ranking and becomes a **budget**: two
positions, then area, then lightness, then hue, spent in the order the reader
needs to compare. Week 2's "experiments on real readers" returns as Part C.
Week 4's denominator lesson becomes the most load-bearing idea of the week —
it is case 2, it is Part C, and it is 8 of Part D's 25 marks.

---

## Week 6 — Class task: the integration checkpoint

Full brief in [`week6/assignments/TASKS.md`](week6/assignments/TASKS.md);
week notes in [`week6/README.md`](week6/README.md).

In-class task, marked out of 25. No new material: Weeks 1–5 arrive together
on one unchecked dataset from a fictional national grid operator.

| Task | Covers | Marks |
|---|---|---|
| Setup & hygiene | Structure, reproducibility, no hand-edited data | 5 |
| A | **Process** — audit, clean, and a decisions table with rules and counts | 5 |
| B | **Visualize** — three charts answering three different kinds of question | 5 |
| C | **Decide** — one figure for the board, normalized, with the counterfactual | 5 |
| D | *Bonus, separate* — make it interactive, or do it again on real data | 5 |

### What is different this week

**The brief does not say what to build.** Every week so far named the chart,
the denominator and the window. This one names the audience and the question
and stops — the student chooses the questions, the chart types, the
denominators, the windows, the class breaks, the projection and the rows to
discard. The deciding is what carries the marks, and the only surviving rule
is Week 3's: anything you decide, declare.

**Processing is marked as heavily as drawing.** Task A is worth the same as
Task C. The three CSVs carry **eleven kinds of defect** between them, each
one a mechanism from Week 3, 4 or 5, mixed together across files of three
different shapes. How many are in each file is published in `TASKS.md`,
along with the numbers a correct clean produces. **What they are is not**,
here or anywhere else in this repository — finding them is the task.

**There is no reader experiment.** Weeks 2 and 5 asked for a timed search or
a two-map activity run on five readers. This task does not, and nothing in
it is marked on what another student understood.

### The data

Synthetic, fixed seed, and set in the **same fictional federation as Week
5** — matching district names, populations and areas, so a Week 5 script
still joins.

| File | Rows | What it carries |
|---|---|---|
| `district_grid.csv` | 25 | 24 districts: population, households, income, electrification, rooftop solar, interruptions |
| `grid_daily.csv` | 3,061 | Six supply zones × ~17 months: a cumulative energy meter, a daily peak load, interruption minutes |
| `generation_mix.csv` | 162 | 18 months of a four-over-eight generation hierarchy, as published |
| `regions.geojson` | 24 | The boundaries, plain GeoJSON — no `geopandas` needed |

### The two anchors the brief is built around

Both are published to students in `TASKS.md`, as confirmations rather than
as explanations.

1. **The daily file ships a counter, not a quantity.** Energy delivered is
   the *change* in the meter reading. Summing the column overstates June
   2026 in zone P1 by **479×** — and the curve still looks plausible, which
   is why nobody catches it by looking. The data dictionary says a meter
   reading is not a quantity of energy; it is still the most-missed line in
   the week.

2. **The count map and the rate map split the budget differently.**
   r(interruptions, households) is **+0.991**, so a raw-count choropleth is
   a population map; per 1,000 households it falls to **+0.175**. Top three
   by count and by rate share **one** district, and that one is on both
   lists because it is poor, not because it is large.

### The toolkits are unchanged on purpose

`vizlib.py`, `tslib.py` and `geolib.py` arrive byte-identical to Weeks 3, 4
and 5. Nothing new was written for this week: the student already has the
tools, and what is marked is whether they reach for the right one unprompted.
`python3 selfcheck.py` confirms all three import and the data loads.

---

## Week 7 — The dashboard: one screen, six weeks

Full brief in [`week7/assignments/TASKS.md`](week7/assignments/TASKS.md);
week notes in [`week7/README.md`](week7/README.md).

The second integration week, and the last new idea of the course:
**interaction**. Week 6 asked for one figure for one reader, with the student
controlling everything that reader saw. Week 7 gives the reader controls, and
names three of them — a Secretary with thirty seconds, a finance director who
will filter to one mode and screenshot it, and a journalist who was sent the
link.

| Task | Covers | Marks |
|---|---|---|
| Setup & hygiene | Structure, reproducibility, no hand-edited data | 2 |
| A | **Process** — audit four files, clean them, and a decisions table | 4 |
| B | **The static spine** — four charts, four kinds of question, one a normalized map | 4 |
| C | **Interact** — one linked or filterable view, and the interaction contract | 4 |
| D | **The one screen** — headline, reading order, channel plan, and the reversal | 4 |
| E | **The note** — parameters, the counterfactual, the ethics clause | 2 |
| F | *Bonus, reported separately* — real data, or your own screen audited on five readers | 5 |

### What is different this week

Everything up to Week 6 could go wrong inside a single chart. Three failures
need more than one panel and a control to exist at all, and this week is
built on them:

1. **The aggregate moves the other way.** The default view of a dashboard is
   the aggregate, so a headline that improves while every group inside it
   gets worse is the one error a reader cannot see by looking.
2. **The filter double counts.** A route runs through four districts, so a
   by-district filter credits it four times. Each filtered view is correct;
   the reader who adds them up is not. In this file that is **3.096×**.
3. **The drill-down does not reconcile.** Children that do not sum to their
   parent, found by the first person who clicks.

Task C's fourth mark is not for the interaction working. It is for naming one
wrong conclusion the interaction makes *easy*, and saying what was done about
it — because a control is an argument you let the reader make without you.

### The anchor the week is built around

The Transit Authority's published headline is that punctuality is improving.
Over 2025 Q2 → 2026 Q2 the network on-time rate goes **78.87% → 80.60%**,
**+1.73 points** — while **all four modes fall**, by 0.85 to 1.31 points.
Nothing is wrong with any of those six numbers.

`dashlib.rate_decomposition()` splits the change: **within −1.10 points, mix
+2.82 points**. Metro went from 10.9% of departures to 21.8% while Bus fell
from 71.6% to 57.6%. The Authority did not get better at running buses — it
ran fewer buses. The reversal survives every sensible choice of window, so
the student cannot pick it away.

### The other distinction the week turns on

**A boarding is not a journey.** The daily returns count boardings (one
person, one vehicle); the fare table counts journeys (one person, one trip,
however many vehicles). The ratio over this file is **1.30**, so the two
columns can never share an axis. It is stated in the data dictionary in those
words, and it is still the line most likely to be missed.

### The toolkit — [`week7/assignments/dashlib.py`](week7/assignments/dashlib.py)

Built on `vizlib` the same way `tslib` and `geolib` are, so a Week 7 screen
inherits the Week 3 palette and export rules by construction.

| Function | What it does |
|---|---|
| `rate_decomposition(...)` | Splits a change in a headline rate into the within-group part and the mix part. Exact, and flags the reversal |
| `overlap_factor(...)` | Does summing by category double count? Week 4's exclusivity test, for a filter |
| `drilldown_check(...)` | Children against parents, and the published total hiding among the parts |
| `channel_conflicts(...)` | One meaning per channel across the whole screen; positional channels reported, not flagged |
| `dashboard_grid` / `kpi_tile` / `callout` / `shared_scale` | The furniture: a named panel grid with a headline band, a stat tile that never signals by colour alone, an annotation with a leader line, and one scale across small multiples |
| `LinkedBrush` / `select_in_rect` | Brushing in plain matplotlib, with a `simulate()` path so a brush can be tested headlessly |

`python3 dashlib.py` self-tests on made-up numbers, including an assertion
that the decomposition is exact.

### The data

Four files and the boundaries, synthetic and seeded, in the **same fictional
federation as Weeks 5 and 6** — matching codes, names, populations and areas,
and `regions.geojson` byte-identical to Week 6's, so a Week 5 or 6 script
still joins.

| File | Rows | What it carries |
|---|---|---|
| `district_transit.csv` | 25 | The district register: population, households, stops, roads, attributed boardings, concession share, vehicles |
| `routes.csv` | 36 | 36 routes: mode, corridor, fleet, the districts each one serves, boardings, punctuality, crowding, cost recovery |
| `ridership_daily.csv` | 2,159 | Four modes × ~18 months: departures scheduled, operated and on time, boardings, delay minutes |
| `fare_revenue.csv` | 288 | 18 months × four modes × the published fare products: journeys and revenue |
| `regions.geojson` | 24 | The boundaries, plain GeoJSON |

**Fourteen kinds of defect** across the four files — five, three, five and
one. The counts are published in `TASKS.md`, along with the numbers a correct
clean produces. What they are is not, here or anywhere else in this
repository.

### Carried forward

`TASKS.md` opens with a table mapping every Week 1–6 idea to the task where
it returns. Week 5 and 6's denominator lesson is the ethics clause again —
r(boardings, population) is **+0.945**, and the top three districts by count
and by rate share exactly **one** district.

---

## Week 8 — The wide file: preprocessing, EDA & dimensionality reduction

Nine thousand three hundred rows by forty-eight columns, and for the first
time the student cannot look at the data and see whether they are right.
Everything up to now ended in a figure, and a figure can be checked by
looking at it. This week ends in a **processed dataset**, which cannot.

Full brief in [`week8/assignments/TASKS.md`](week8/assignments/TASKS.md);
the week's own notes in [`week8/README.md`](week8/README.md).

| Task | Covers | Marks |
|---|---|---|
| Setup & hygiene | Structure, reproducibility, a stated seed, no hand-edited data | 2 |
| A | **Process** — audit three files on 48 columns, fix them, and a decisions table | 4 |
| B | **Statistics** — the summary table, the missingness *mechanism*, the imputation priced | 3 |
| C | **Explore** — four figures, and the reversal drawn rather than mentioned | 4 |
| D | **Reduce** — ten steps of PCA by hand on five patients, then PCA on the panel | 4 |
| E | **The honest number** — the column that must not be there, selection against extraction, the leak measured | 3 |
| F | *Bonus, reported separately* | 5 |

### The case

The Federal Ministry of Health ran a national screening drive. Three
unchecked files arrive with a one-page memo from the analyst who has since
left, making four claims — a mean HbA1c of 6.65%, a **positive** correlation
between exercise and cholesterol, a PCA finding one dominant factor, and a
questionnaire arm predictable at 66%. All four are arithmetically defensible
and all four are wrong. Three of the five tasks are the refutations.

### The four failures

Nothing new is taught except what breaks once you *process* data rather than
only draw it.

1. **The hole you filled changed the answer.** `hba1c_pct` is blank in
   **46.2%** of patients whose glucose was under 100 and **3.1%** of those
   over 126 — the clinic ordered the test when the glucose gave it a reason.
   Mean-imputing leaves the bias where it was (**6.650** before and after,
   against an audited **6.48**) and cuts the sd by **15%**, taking a sixth of
   the column's correlation with glucose with it. Regression-imputing lands
   on **6.485 / 0.786**.
2. **One number hid two opposite stories.** Week 7's reversal, as a
   correlation: pooled **+0.2518**, and **−0.726** to **−0.751** inside every
   one of the three urbanicity groups. `edalib.pooled_vs_within()` measures it.
3. **PCA answered a question about the units.** One column is a self-reported
   income in rupees and it is **99.9968%** of the raw total variance, so the
   unscaled PCA reports PC1 = **99.997%** and PC1 *is* that column.
4. **The score was about your own test set.** On the 200-row pilot, selecting
   the best 10 of 496 engineered features on all the rows first predicts a
   **randomised** questionnaire arm at **0.6610**. Done honestly it scores
   **0.5275** against a chance rate of **0.5250**. The gap is **+0.1335** and
   it is worth nothing.

### The distinction the week turns on

**A measurement is not a number you computed from measurements, and neither
is a number recorded afterwards.** The data dictionary marks every one of the
48 columns `measured`, `derived`, `after` or `admin`.

- **derived**: `glucose_mmol` is `glucose_mgdl` ÷ 18.0182; `ldl_calc_mgdl` is
  Friedewald on three others. Six of the 31 numeric columns are an exact
  linear combination of others, in **two** dependent sets, and only **one** of
  the six has a pairwise correlation above 0.97 with anything — so five are
  invisible to a heatmap. A third, `egfr`, is a power law and is not linearly
  recoverable at all.
- **after**: `meds_dispensed` alone scores **0.9686** against a baseline of
  **0.7410**. A column with an AUC of 0.994 is the most dangerous column in
  the file, not the best one.

### The toolkit — [`week8/assignments/edalib.py`](week8/assignments/edalib.py)

Nineteen functions, built on `vizlib` the same way `tslib`, `geolib` and
`dashlib` are.

| Function | What it does |
|---|---|
| `audit_frame` / `code_scan` / `duplicate_report` | The audit: dtypes, blanks, ranges, constants, operator codes, and whether repeated keys *conflict* |
| `missingness_report(...)` | Whether a column's blanks depend on another column, as a standardised difference. The MCAR / MNAR test |
| `twin_columns(...)` | Pairs above `\|r\| = 0.95`, **and** columns that are an exact linear combination of the others |
| `constant_columns(...)` | Near-constant columns on a scale-free measure, because `VarianceThreshold` is a unit trap |
| `stat_table` / `centre_advice` / `outlier_fences` | Centre, spread and shape; which average to quote and why; the IQR fence against the z rule and where they disagree |
| `pooled_vs_within(...)` | Pooled `r` against the within-group `r`s, with a `reversal` flag. Week 7's `rate_decomposition()` for a scatter plot |
| `imputation_effect(...)` | What each fill strategy does to a column's mean, its spread and its correlations |
| `pca_fit(...)` | PCA in six lines of numpy. Matches `sklearn` to 1e-8, so no install is needed |
| `scale_sensitivity(...)` | PCA with and without standardising, side by side, and the column that ate the unscaled one |
| `scree` / `loading_table` / `variance_vs_signal` | The scree plot with *both* candidate `k`s marked, what each component is made of, and variance against signal |
| `honest_vs_leaked(...)` | The same model scored twice — inside the pipeline, and selected on all the rows first. The gap is the leak |
| `distance_fidelity(...)` | Spearman `r` between high-dimensional and 2-D distances. The number behind "distances in a t-SNE plot lie" |

`python3 edalib.py` self-tests on made-up numbers, including an assertion
that `pca_fit()` on the five-patient file returns explained-variance ratios
of exactly `[0.95, 0.05]`.

### The data

Synthetic and seeded, in the **same fictional federation as Weeks 5–7** —
matching codes, names, populations and areas, and `regions.geojson`
byte-identical to Week 7's.

| File | Rows | Cols | What it carries |
|---|---|---|---|
| `screening_panel.csv` | 9,300 | 48 | One screening visit per row: the patient, a 26-column lab panel, three instrument-housekeeping columns, a randomised questionnaire arm, and the label |
| `lab_batches.csv` | 39 | 7 | The laboratory register: machine, site, calibration date, offset, technician |
| `district_health.csv` | 25 | 12 | The district register: population, households, clinics, screened, diagnosed |
| `regions.geojson` | 24 | — | The boundaries, plain GeoJSON |
| `pca_five.csv` | 5 | 3 | Five patients, two measurements, chosen so the ten-step derivation comes out exact. No defects |

**Twenty kinds of defect** across the three CSVs — sixteen, three and one.
The counts are published in `TASKS.md`, along with the numbers a correct
clean produces. What they are is not, here or anywhere else in this
repository.

### Three rules for `k`, three different answers

| Rule | `k` | What it costs |
|---|---|---|
| 95% of the variance | **19** of 24 | Discards five columns. Not a reduction |
| The elbow | **4** | Keeps 53% of the variance, and **0.854** accuracy against **0.871** for all 24 |
| What the model wanted | **6** | 99% of the full-model accuracy from six numbers |
| LDA, two classes | **1** | **0.870** — within 0.001 of all 24 columns |

All four are in the lecture. Picking one and defending it is the mark.

### Carried forward

Week 5, 6 and 7's denominator lesson, at its strongest yet:
r(diagnosed, population) is **+0.9766**, r(rate, population) is **−0.0592**,
and the top three districts by count and by rate share **zero** districts.
The Ministry is siting six clinics with that figure.
