# Data dictionary

All data here is **synthetic**, generated for CDB601220 Week 8 from a fixed
seed, so every student works from identical files. The scenario is
illustrative and the patients are not real; the defects in the files are not
illustrative.

The geography is the **same fictional federation as Weeks 5, 6 and 7** — 24
districts over 66–74°E, 24–36°N, no real place — this time as the **Federal
Ministry of Health** holds it. District codes, names, populations, households
and areas match those weeks, and `regions.geojson` is **byte-identical** to
Week 7's, so anything you built then still joins.

This dictionary tells you what the columns **mean** and what unit they are
in. It does not tell you what is wrong with them. That is Task A.

---

## The one distinction the whole week turns on

**A measurement is not a number you computed from measurements, and neither
is a number recorded afterwards.**

A CSV cannot tell these three apart. Every column below is one of them, and
the column marked `kind` says which:

| `kind` | What it is | What it is for |
|---|---|---|
| **measured** | The analyser, the cuff or the form produced this number from the patient | Evidence |
| **derived** | Arithmetic on other columns in this same file | **Not** independent evidence |
| **after** | Recorded *after* the screening decision was made | **Not** an input to anything that predicts that decision |
| **admin** | Housekeeping — an id, a batch, a version, a cohort | Joins and bookkeeping |

Three consequences you are marked on:

- A **derived** column carries no information its parents do not. Put it
  beside them in a correlation heatmap and you will see a pair at `r ≈ 1`
  and conclude the two "agree", when in fact one *is* the other. Put both
  into PCA and you have voted twice for the same measurement, which moves
  the axes.
- Some derived columns are **exactly** a linear combination of three or four
  others. No pair of them is correlated above 0.97, so no pairwise check
  finds it. `edalib.twin_columns()` has a `dependent` key for this reason.
- An **after** column predicts the outcome almost perfectly, because it was
  caused by it. A model that uses one is not a screening model; it is a
  restatement of the answer. Finding it is Task E's first mark.

The dictionary marks the `kind` of every column. It does **not** mark which
columns are a nuisance, which are near-constant, which carry operator codes,
or which are in a unit that will dominate an unscaled analysis. Those are
findings, and they are Task A and Task D.

## Codes, not blanks

These are instrument and clinic returns. An instrument records *why* a
number is absent with a code rather than an empty cell, and a form records
"not applicable" as text. A value that cannot occur in a living patient — a
negative concentration, an age of 999, a systolic pressure of 0 — is a code,
not a measurement. Week 1's rule applies, and this week it has teeth:
`mean()` does not know the difference and will not warn you.

Note also that `pandas.read_csv` has opinions about which *strings* are
missing. Some of what you will see as `NaN` is spelled out in the file. If
you want to know what a cell actually says, read with
`keep_default_na=False` once, look, then read it normally.

## Blanks with a reason

A blank is not always an accident. Some of the blanks in this file are there
**because of what the number would have said** — a test the clinic did not
order, for a patient who did not look like they needed it. Filling that
column with its own mean inserts the average of the patients who *were*
tested into the rows of the patients who were not. `edalib.missingness_report()`
tests for it and `edalib.imputation_effect()` prices it.

---

## `screening_panel.csv` — the screening drive

**9,300 rows as filed. 48 columns.** One row is one patient's screening
visit, as submitted by the clinic to the Ministry's registry. The registry
accepts whatever a clinic files, in whatever order, and does not reject a
re-submission.

### Identity and administration

| Column | Kind | Type | Unit | Meaning |
|---|---|---|---|---|
| `patient_id` | admin | text | — | `PH-00001` … . The patient key |
| `district_code` | admin | text | — | `D01` … `D24`. The join key to `district_health.csv` and `regions.geojson` |
| `district_name` | admin | text | — | District name as typed by the clinic |
| `visit_date` | admin | text | date | The date of the screening visit, as the clinic wrote it |
| `batch_id` | admin | text | — | The lab batch the blood sample ran in. The join key to `lab_batches.csv` |
| `cohort` | admin | text | — | `pilot` for the November 2025 pilot, `main` for the national drive from January 2026 |
| `panel_version` | admin | text | — | Which revision of the lab panel the clinic was running |
| `consent_flag` | admin | int | 0/1 | 1 if the patient consented to their data being used for research |

### The patient, as the form recorded them

| Column | Kind | Type | Unit | Meaning |
|---|---|---|---|---|
| `sex` | measured | text | — | Recorded sex, as typed |
| `age_years` | measured | int | years | Age at the visit |
| `age_band` | derived | text | — | `18-29`, `30-44`, `45-59`, `60+`. Computed by the clinic's software from `age_years` |
| `urban_rural` | measured | text | — | `Urban`, `Peri-urban`, `Rural`. Where the patient lives |
| `smoking` | measured | text | — | Smoking status, as typed |
| `diet_quality` | measured | text | — | `poor`, `fair`, `good`. The dietitian's three-level rating |
| `insurance` | measured | text | — | `none`, `state`, `private` |
| `activity_score` | measured | float | 0–100 | Self-reported physical-activity index. Higher is more active |
| `income_household_pkr` | measured | int | PKR/year | Household income, as reported by the patient |

### The lab panel

Twenty-six columns from one blood draw and one clinic visit.

| Column | Kind | Type | Unit | Meaning |
|---|---|---|---|---|
| `bmi` | measured | float | kg/m² | Body-mass index |
| `sbp_mmhg` | measured | int | mmHg | Systolic blood pressure |
| `dbp_mmhg` | measured | int | mmHg | Diastolic blood pressure |
| `pulse_bpm` | measured | int | beats/min | Resting pulse |
| `glucose_mgdl` | measured | float | mg/dL | Fasting plasma glucose |
| `glucose_mmol` | **derived** | float | mmol/L | The same measurement, divided by 18.0182 |
| `hba1c_pct` | measured | float | % | Glycated haemoglobin. Ordered at the clinician's discretion |
| `chol_total_mgdl` | measured | float | mg/dL | Total cholesterol |
| `hdl_mgdl` | measured | float | mg/dL | HDL cholesterol |
| `trig_mgdl` | measured | float | mg/dL | Triglycerides |
| `ldl_calc_mgdl` | **derived** | float | mg/dL | LDL by the Friedewald equation: `chol_total − hdl − trig/5` |
| `creatinine_mgdl` | measured | float | mg/dL | Serum creatinine |
| `egfr` | **derived** | float | mL/min/1.73m² | Estimated GFR, computed from `creatinine_mgdl`, `age_years` and `sex` |
| `hb_gdl` | measured | float | g/dL | Haemoglobin |
| `wbc_k` | measured | float | ×10³/µL | White cell count |
| `platelets_k` | measured | int | ×10³/µL | Platelet count |
| `alt_u` | measured | float | U/L | Alanine aminotransferase |
| `ast_u` | measured | float | U/L | Aspartate aminotransferase |
| `tsh_miu` | measured | float | mIU/L | Thyroid-stimulating hormone |
| `crp_mgl` | measured | float | mg/L | C-reactive protein |
| `vitd_ngml` | measured | float | ng/mL | 25-hydroxyvitamin D |
| `ferritin_ngml` | measured | float | ng/mL | Serum ferritin |
| `albumin_gdl` | measured | float | g/dL | Serum albumin |
| `sodium_mmol` | measured | float | mmol/L | Serum sodium |
| `potassium_mmol` | measured | float | mmol/L | Serum potassium |

### Instrument housekeeping

The analyser writes three of its own numbers into every record. They are
real measurements — of the analyser.

| Column | Kind | Type | Unit | Meaning |
|---|---|---|---|---|
| `plate_well_noise` | measured | float | arbitrary | Per-well background signal on the plate |
| `machine_drift_units` | measured | float | arbitrary | The analyser's calibration drift reading at run time |
| `assay_counts_raw` | measured | int | counts | Raw photon counts for the run, before conversion |

### The outcome

| Column | Kind | Type | Unit | Meaning |
|---|---|---|---|---|
| `questionnaire_arm` | admin | int | 0/1 | Which of two **randomised** questionnaire versions the patient was given. Assigned by the registry's random number generator at check-in |
| `meds_dispensed` | **after** | int | 0/1 | 1 if the pharmacy dispensed medication to this patient at the end of the visit |
| `diagnosis` | measured | int | 0/1 | 1 if the clinician recorded a positive screen. **This is the label** |

`questionnaire_arm` is in the file on purpose. It is the one column in the
federation whose value is known to be unrelated to everything else, which
makes it the only honest test bench you have: any method that appears to
predict it is measuring your procedure, not the patients. Task E uses it.

---

## `lab_batches.csv` — the laboratory register

**39 rows as filed. 7 columns.** One row per lab batch, as the four regional
laboratories registered them.

| Column | Kind | Type | Unit | Meaning |
|---|---|---|---|---|
| `batch_id` | admin | text | — | `B001` … . The join key from `screening_panel.csv` |
| `machine` | admin | text | — | The analyser model the batch ran on, as the lab typed it |
| `lab_site` | admin | text | — | Which of the four laboratories ran it |
| `calibration_date` | admin | text | date | When that analyser was last calibrated |
| `offset_units` | measured | float | arbitrary | The calibration offset applied to the batch |
| `technician` | admin | text | — | Who ran the batch |
| `plate_rows` | admin | int | rows | How many rows of the plate the batch used |

The screening drive ran from **November 2025 to September 2026**. A
calibration that has not happened yet did not calibrate anything.

---

## `district_health.csv` — the district register

**25 rows as filed. 12 columns.** The Ministry's register of the districts
the drive covered, exported from the programme database. Population,
households, area and income match Weeks 5–7 exactly.

| Column | Kind | Type | Unit | Meaning |
|---|---|---|---|---|
| `code` | admin | text | — | `D01` … `D24`. The join key to `regions.geojson` |
| `district` | admin | text | — | District name as held in the register |
| `population` | measured | int | people | Resident population |
| `households` | measured | int | households | Households |
| `area_km2` | measured | float | km² | Land area |
| `lon`, `lat` | measured | float | degrees | A point inside the district |
| `income_pc_usd` | measured | int | USD/person/year | Income per head |
| `clinics` | measured | int | clinics | Screening clinics operating in the district |
| `screened` | measured | int | people | People screened in the district over the whole drive |
| `diagnosed` | measured | int | people | Positive screens in the district over the whole drive |
| `staff_per_10k` | derived | float | staff/10,000 people | Health staff per ten thousand residents |

`screened` and `diagnosed` are the **programme totals** for the district.
`screening_panel.csv` is the Ministry's **sample** of the same drive, which
is why its district counts are far smaller and must never be compared to
these without saying which is which.

The denominator lesson from Weeks 5, 6 and 7 is in this file too, and this
time it is the strongest it has been: a map of `diagnosed` is a map of
`population`.

---

## `regions.geojson` — the boundaries

24 Polygon features, plain **GeoJSON**, readable with the standard-library
`json` module or `geolib.read_geojson()`. No `geopandas` needed. Each feature
carries `code` and `name`. Byte-identical to Week 7's file.

---

## `pca_five.csv` — the hand check

**5 rows. 3 columns.** Five patients, two measurements, chosen so that every
number in the ten-step PCA derivation comes out exact. This file has **no
defects**; it is a worked example you redo on paper and then reproduce in
code. Task D1.

| Column | Kind | Type | Unit |
|---|---|---|---|
| `patient_id` | admin | text | — |
| `bmi` | measured | int | kg/m² |
| `sbp_mmhg` | measured | int | mmHg |

---

## What is not in here

The number of defects in each file is published in `TASKS.md`. The list is
not, in any file, in any comment, or in the repository. Neither is the
generator.
