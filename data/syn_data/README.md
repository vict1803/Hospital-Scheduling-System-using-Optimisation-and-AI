# Hospital Staff Scheduling: Synthetic Dataset (ED and ICU)

Synthetic dataset for an AI-assisted rostering system (CP-SAT optimiser plus demand forecasting) covering **one MOH-type hospital**, limited to the **Emergency and Trauma Department (ED)** and the **Intensive Care Unit (ICU)**, and to **doctors and nurses**.

Real hospital rostering data is not available to the team, so the dataset is synthetic. It follows the hybrid approach proposed at the mid-semester pitch: published Malaysian data informs the generator, while workforce rules draw from MOH policies and news reports.

The dataset is produced by `generate_dataset.py` (seeded, reproducible) and checked by `validate_dataset.py`. Both are in the package with `scenario_config.json`.

**The CSV files contain data only, not provenance.** They have no source, status or notes columns, which means they can be loaded directly without extra cleaning. The value of each field and where it came from are documented in section 6 and in the report.

---

## 0. Rule: no unsourced facts

A real-world number should enter the dataset only when we have a source for it. Anything we cannot justify is left empty. Section 6 labels every field with one of five statuses.

| Status | Meaning |
|---|---|
| `sourced` | Taken directly from one of the cited sources in section 1 |
| `derived` | Calculated from sourced values, with the calculation stated |
| `design_choice` | A modelling or scope decision made for this project, rather than a statement about real hospitals |
| `scenario` | A test parameter from `scenario_config.json` that can be varied and reported (for example, staffing counts or leave density). Results using it are scenario results, not claims about real hospitals |
| `to_be_sourced` | No source has been found yet, so the value is left empty. A hard rule with this status is not enforced by the validator or the solver |

Synthetic identifiers such as staff IDs, dates and row labels are generated for the experiment. They are not observations from a hospital.

---

## 1. Source key

| Tag | Source | Notes |
|---|---|---|
| **Proj** | Team pitch, scope and SMART goals (SG-01 to SG-05) | Includes the meeting finding that approved leave arrives from an external system |
| **GHOP-2025** | MOH Medical Programme (2025). *General Hospital Operational Policy*, 3rd ed. https://moh.gov.my/moh/resources/FLIPBOOK/MOH_GUIDELINE_FINAL_BOOK_EBOOK_SINGLE_compressed.pdf | Read up to about page 59 (chapters 1 to 5). **Chapter 6 (staffing strategy, work attendance and leave) and flexi working hours (5.6.6) are not yet read** |
| **Bernama-2025** | Bernama (2025, 14 July). [Title to confirm] Report on the 42-hour shift week for MOH shift staff. https://bernama.com/misc/rss/news.php?id=2445225 | Reports the Public Service Department exemption of 11 July 2025 |
| **FMT-2024** | Free Malaysia Today (2024, 20 November). Concerns raised over increase in working hours for ward nurses. https://www.freemalaysiatoday.com/category/nation/2024/11/20/concerns-raised-over-increase-in-working-hours-for-ward-nurses | Current nurse shift times |
| **SAGE-2024** | Lee, K. Y., Zakaria, N., et al. (2024). [Title to confirm] Study of burnout among shift-working nurses. *SAGE Open Nursing*. https://doaj.org/article/5cf35e67618a442ab7f1107e7e861abf | Complete the author list from the page |
| **CB-2022** | CodeBlue (2022, December). Private hospitals' emergency rooms full amid nursing shortage. https://codeblue.galencentre.org/2022/12/private-hospitals-emergency-rooms-full-amid-nursing-shortage/ | Former MOH director of nursing on ICU ratios (1:1 or 1:2) |
| **STAR** | CodeBlue (2025, February). STAR project shows limited success in reducing HTAR's non-critical emergency cases. https://codeblue.galencentre.org/2025/02/star-project-shows-limited-success-in-reducing-htars-non-critical-emergency-cases-report/ | HTAR Klang |
| **HTAR-ED** | PMC12940093. ED utilisation at HTAR Klang. https://pmc.ncbi.nlm.nih.gov/articles/PMC12940093/ | Survey, n = 381 |
| **Wait-MOH** | CodeBlue (2026, March). MOH: median wait for ward bed from ED 144 minutes. https://codeblue.galencentre.org/2026/03/moh-median-wait-for-ward-bed-from-emergency-department-144-minutes/ | |
| **Wait-MM** | Malay Mail (2026, 27 October). Nearly 72pc of major hospitals record bed waiting times under eight hours. https://www.malaymail.com/news/malaysia/2026/10/27/nearly-72pc-of-major-hospitals-record-bed-waiting-times-under-eight-hours-says-dzulkefly/240789 | |
| **IHH** | IHH Healthcare operational highlights. https://ihhmy.listedcompany.com/operational_highlights.html | Private-hospital profile |
| **Dengue-news** | CodeBlue (2026, August). Private hospitals see rise in dengue fever admissions. https://codeblue.galencentre.org/2026/08/private-hospitals-see-rise-in-dengue-fever-admissions/ | |
| **Dengue-TS** | PMC12980637. Time-series decomposition and modelling of dengue cases in Malaysia, 2022 to 2024. https://pmc.ncbi.nlm.nih.gov/articles/PMC12980637/ | |
| **HF-2024** | MOH (2025). *Health Facts 2024* (2023 data) | Used from a supplied summary; original PDF not read |
| **EMTS-2023** | MOH (2023). *Standard Practice Guidelines for Assistant Medical Officers in Emergency Medicine and Trauma Services* | Used from a supplied summary; original not read |
| **SSF-2016** | MOH (2016). *Specialty and Subspecialty Framework of MOH Hospitals under the 11th Malaysia Plan* | Used from a supplied summary; dated, classification only |
| **UPM-ICU** | UPM/Curtin study of a 16-bed MOH teaching-hospital ICU, 2009 to 2010. https://opus.cloud1.lib.uts.edu.au/bitstream/10453/15561/1/2010005049.pdf | Authors to complete; old, single hospital |
| **Method refs** | Soto et al. (2013); Alaouchiche et al. (2024); Fattouh et al. (2026); Google OR-Tools employee scheduling guide | Cited in the project pitch |

Authors, titles marked "to confirm", and dates for the PMC and news items must be completed from each page before they go into an APA reference list.

---

## 2. Package contents and layout

```
hospital_scheduling_dataset.zip
├── generate_dataset.py          seeded generator (python generate_dataset.py --out ./hospital_scheduling)
├── validate_dataset.py          validator (python validate_dataset.py ./hospital_scheduling --solve)
├── scenario_config.json         every scenario parameter, in one place
├── validation_report.txt        output of the last validator run
├── CHANGES.md                   what changed from the first uploaded CSVs
└── hospital_scheduling/
    ├── 01_hospital_reference/
    │   ├── hospital.csv
    │   ├── departments.csv
    │   ├── shifts.csv
    │   └── staff.csv
    ├── 02_workforce_constraints/
    │   ├── staff_skills.csv
    │   ├── staff_availability.csv      (hard unavailability and soft preferences)
    │   ├── leave_requests.csv
    │   └── scheduling_rules.csv
    ├── 03_operational_demand/
    │   ├── calendar_factors.csv
    │   ├── patient_demand.csv
    │   ├── staffing_requirements.csv
    │   └── calibration_targets.csv
    └── 04_evaluation/
        ├── historical_schedules.csv
        └── disruption_events.csv
```

| Folder | Purpose |
|---|---|
| `01_hospital_reference` | Defines the hospital, units, shift grid and workforce |
| `02_workforce_constraints` | Defines who can work, when, and under what rules |
| `03_operational_demand` | Defines how many staff are needed, plus the sourced numbers a generated demand series must reproduce |
| `04_evaluation` | Manual-style baseline roster and scripted disruptions for comparison and testing |

The optimiser's own output is not part of the dataset. It is generated at runtime and stored in the application database.

**Design notes.** Preferences live in `staff_availability.csv` (a `preference` and `preference_weight` beside the hard `availability_status`), so there is no separate preferences file. Each rule has a `rule_id` so a CP-SAT constraint can carry an assumption literal and an infeasible solve can report which rule broke (Proj, SG-02).

---

## 3. Generating and validating

```
pip install ortools                      # only needed for --solve
python generate_dataset.py --out ./hospital_scheduling
python validate_dataset.py ./hospital_scheduling --solve --report validation_report.txt
```

The generator uses a fixed seed (`seed` in `scenario_config.json`), so running it again from the package produces byte-identical files. The planning horizon is four weeks, beginning Monday 4 January 2027, with 50 staff (Proj, SG-02).

**What the validator checks**

| Check | What it covers |
|---|---|
| Schema | Every file is present, each header has the exact expected name, and no extra provenance column or stray whitespace has slipped in |
| Keys | Primary keys are unique and all foreign keys point to a matching record |
| Values | Dates, weekdays, shift lengths, the 24-hour grid and derived fields such as `ed_total` = `ed_green` / 0.352 are consistent; only doctor and nurse roles are allowed |
| Sourced values | Critical values are checked against their sources: shift times, the 42-hour week, six night shifts a month, the 1:1 ICU nurse ratio, ICU bed share and 24-hour operation. A change is an error. Hard rules with no value are reported as NOT ENFORCED |
| Coverage | Each shift has enough available staff, and weekly hours remain plausible for each department and role |
| Baseline | Violation flags in `historical_schedules.csv` are recomputed and checked against the stored values |
| Feasibility | With `--solve`, OR-Tools CP-SAT tries to prove that a roster exists under the enforced hard rules |

The CSV files do not carry status columns, so the validator cannot verify provenance labels. Instead, it checks the values against the pinned sources; this README records the reasoning behind those values.

**Result on the shipped dataset:** 0 errors, 2 warnings. CP-SAT returned OPTIMAL in 0.19 seconds (4,081 variables). 764 baseline assignments, 107 flagged (14%): missed leave, unavailable, double booking, weekly hours exceeded and skill mismatch.

**Fault-injection tests.** We deliberately introduced 15 types of problems to see whether the checks would catch them. The validator found 14 as errors and 1 as a warning. Examples include an extra provenance column, duplicate department IDs, header whitespace, altered shift lengths or weekly hours, changed night and ICU thresholds, an out-of-scope role, inconsistent violation flags or demand totals, missing rule weights, and staffing or leave changes that break coverage. The staff cuts correctly made CP-SAT return INFEASIBLE. The warning concerned an invented dengue index, which the validator cannot distinguish from a plausible real value.

---

## 4. Calibration targets (sourced values only)

The numbers are stored in `calibration_targets.csv` as quantity, value and unit. This table gives their sources. A generated demand series must reproduce them.

| Quantity | Value | Source | Status |
|---|---|---|---|
| ED Green Zone cases per day, Apr 2024 (HTAR) | about 102 | STAR | sourced |
| Weekend Green Zone cases (HTAR) | Saturday up to 119; Sunday up to 134 | STAR | sourced |
| Lowest midweek Green Zone cases (HTAR) | as low as 76 | STAR | sourced |
| Green share of ED visits, 2022 (HTAR) | 35.2% of about 53,360 visits | HTAR-ED | sourced |
| Total ED arrivals per day | about 290 (102 / 0.352) | STAR, HTAR-ED | derived (mixes 2024 and 2022, so an approximate scale) |
| Green Zone arrival time of day | 2 to 7pm 42%; 7pm to midnight 37%; midnight to 8am 12.1%; 8am to 2pm 8.9% | HTAR-ED (convenience sample) | sourced |
| National median ED-to-ward wait | 144.4 minutes | Wait-MOH | sourced |
| HTAR ED-to-bed wait | 504 minutes (Mar 2023), 732 (Apr 2024); benchmark 240 | STAR | sourced |
| Hospitals meeting wait targets (Jun 2026) | 71.8% of Type 1 and 2 under 8 hours; 91.3% of Type 3 and 4 under 4 hours | Wait-MM | sourced |
| HTAR occupancy and stay | 77.5% (2021) to 89.5% (2023); about 4.8 days | STAR | sourced |
| Private occupancy and stay | 63% to 72% (FY2022 to FY2025); 3.0 days | IHH | sourced |
| National dengue cases to 9 July 2026 | 42,848 vs 31,790 a year earlier | Dengue-news | sourced |
| ICU admissions, one 16-bed MOH ICU (2009 to 2010) | about 70 to 90 per month | UPM-ICU | sourced (old, single site) |
| ICU nurse to patient norm | 1:1 | GHOP-2025 5.4.5 | sourced |
| ICU beds as a share of acute beds | 3% to 5% (Type 1 and 2 hospitals) | GHOP-2025 5.4.5 | sourced |

Context only, not used to generate values: 149 MOH hospitals and 45,964 beds, 118,309 registered nurses (1:282) and 82,227 doctors (1:406) in 2023 (HF-2024).

---

## 5. File reference

This section explains what each file contains and why it is useful. Field statuses are listed in section 6.

### 5.1 `01_hospital_reference/hospital.csv`

- **Purpose:** gives the model a configurable place to describe a hospital (Proj, non-functional requirements).
- **Source:** Proj; GHOP-2025 (the ICU-bed rule applies to Type 1 and 2 hospitals).

`total_acute_beds` is empty (no source yet).

### 5.2 `01_hospital_reference/departments.csv`

- **Purpose:** defines the two departments and their 24-hour coverage (Proj scope).
- **Source:** GHOP-2025 5.4.2 (emergency services on a 24-hour basis) and 5.4.5 (ICU nurse ratio applies during all shifts; ICU beds at least 3% to 5% of acute beds in Type 1 and 2 hospitals).

ICU beds can be derived as share x `total_acute_beds` once the latter is set. `beds` is empty for both units.

### 5.3 `01_hospital_reference/shifts.csv`

- **Purpose:** gives the forecast a numeric demand period for each shift (Proj, SG-05).
- **Source:** FMT-2024 (nurse shifts 7am to 2pm, 2pm to 9pm, 9pm to 7am); Bernama-2025 (nurses officially work seven hours per shift).

**Doctors use the nurse grid as a scenario**, because no doctor shift pattern was found. In November 2024, hospitals were reported to be considering 7am to 3pm, 3pm to 10pm and 10pm to 7am for a planned 45-hour week (FMT-2024). Nurses were later exempted (Bernama-2025), so confirm the pattern still in use with your supervisor or a hospital contact.

### 5.4 `01_hospital_reference/staff.csv`

- **Purpose:** distinguishes doctors and nurses, who have different requirements, and supports role-based access control (Proj, SG-01).
- **Source:** GHOP-2025 3.1 (departments led by specialists or medical officers; Assistant Medical Officers and Healthcare Assistants are separate cadres, out of scope here).

The shipped scenario has 6 ED doctors, 15 ED nurses, 6 ICU doctors and 23 ICU nurses.

### 5.5 `02_workforce_constraints/staff_skills.csv`

- **Purpose:** supports skill-mix restrictions and controlled cross-ward reassignment (Proj).
- **Source:** GHOP-2025 5.4.2 (triage by trained personnel) and 5.4.5 (ICU patients are cared for by the intensive care team).

ICU staff carry the `Intensive Care` skill. ED-only staff cannot cover ICU (derived from GHOP-2025 5.4.5). Skill levels and certificate expiry were dropped because no source exists.

### 5.6 `02_workforce_constraints/staff_availability.csv`

This file records exceptions only. Any staff-date-shift combination not listed is treated as available with a neutral preference.

- **Purpose:** lets the model manage availability and weighted staff preferences (Proj, SG-03).

### 5.7 `02_workforce_constraints/leave_requests.csv`

- **Purpose:** represents approved leave that arrives from an external system and must be respected. Pending and rejected leave are not enforced (Proj, team meeting finding).

### 5.8 `02_workforce_constraints/scheduling_rules.csv`

This file contains both hard and soft rules, with separate settings for each role. Every rule has a `rule_id`, allowing CP-SAT to report which rule prevents a feasible schedule (Proj, SG-02).

- **Purpose:** keeps rules configurable by role while supporting fairness and minimal-change re-optimisation (Proj, SG-03 and objective 3).
- **Source:** Proj; Bernama-2025; SAGE-2024; GHOP-2025; Soto et al. (2013); Google OR-Tools employee scheduling guide.

Notes:
- **R001 and R002:** on 11 July 2025, the Public Service Department exempted nurses, community nurses, ED medical officers, assistant medical officers and healthcare assistants from the 45-hour shift week. Bernama describes this as a change from 45 to 42 weekly shift hours. This 42-hour limit is not necessarily a legal maximum including overtime, so treating it as a hard cap is a design choice. A later extension was reported in CodeBlue, so the rule for 2026 should be confirmed.
- **R003 to R006:** these rules have no values and are not enforced. Until we source a limit or add a clearly labelled scenario value, the solver may schedule back-to-back shifts. ICU doctors may also exceed a healthy weekly workload. The validator warns about this on every run.
- **R012:** SAGE-2024 found that nurses working more than six night shifts a month were 2.6 times more prone to burnout. This evidence threshold informs a soft preference, not a legal limit.
- **Penalty weights** (5, 5, 8, 10) are scenario values.

### 5.9 `03_operational_demand/calendar_factors.csv`

Regressors known for future dates, for the forecasting model.

- **Purpose:** captures the seasonal and holiday effects identified in the project objectives (Proj).
- **Source:** STAR (weekend effect); Dengue-news and Dengue-TS (dengue trend).

`is_public_holiday` is empty (import the official Malaysian calendar). `dengue_index` is empty; it is to be derived from MOH weekly dengue counts (Dengue-TS), using a lagged value because it is not known in advance.

**Future integration:** for now, the values are stored in CSV files. A later version could retrieve them through an API, where applicable.

### 5.10 `03_operational_demand/patient_demand.csv`

- **Purpose:** provides the time series used by ARIMA, SARIMA or Prophet, evaluated against a last-week baseline (Proj, SG-05; Fattouh et al., 2026).

- **Current content:** the file contains a scenario value for ICU occupied beds per day (4). It has no ED rows because the available sources provide anchor values rather than a daily series; those anchors are in `calibration_targets.csv`. We have not found enough evidence for a Monday-to-Friday ED pattern, so the ED series remains an open item (section 8).
- **Derived field:** `ed_total` = `ed_green` / 0.352 (HTAR-ED), checked by the validator whenever ED rows exist.

### 5.11 `03_operational_demand/staffing_requirements.csv`

This file contains ratios and minimum staffing levels used to translate demand into a headcount. The final requirement is calculated during validation and solving rather than stored.

- **Purpose:** helps turn predicted demand into an appropriate staffing level (Proj, SG-05).
- **Source:** the ICU nurse ratio of 1:1 is the MOH "ideal nursing norm according to the level of Intensive Care" (GHOP-2025 5.4.5). A former MOH director of nursing describes ICU practice as 1:1 or 1:2 (CB-2022).

ED nurses (3 per shift), ED doctors (1) and ICU doctors (1) have no source, so they are scenario values. Replace them when MOH norms are found.

### 5.12 `03_operational_demand/calibration_targets.csv`

The sourced demand numbers are stored in `calibration_targets.csv` with a quantity, value and unit. Section 4 explains their sources and the figures themselves.

### 5.13 `04_evaluation/historical_schedules.csv` 

A manual-style baseline roster for the four-week period. A simple planner generated it, with a tendency to favour certain staff and occasionally place an ED colleague on the ICU roster.

- **Purpose:** provides a comparison point for double bookings, missed leave, hour violations and uneven workloads (Proj, PS1; SG-02 and SG-03).
- **Source:** Proj. It is generated, not real, and must be described that way in the report.

Violation types: `missed_leave`, `unavailable`, `double_booking`, `weekly_hours_exceeded`, `skill_mismatch`. Flags are not typed by hand: the validator recomputes them from the rules and compares. The `source` column marks the roster's origin, so rosters from the manual baseline and from the optimiser can be combined.

### 5.14 `04_evaluation/disruption_events.csv`

Scripted events for testing whether the system can reoptimise quickly with as few roster changes as possible.

- **Purpose:** shows how the system adapts to disruptions while keeping roster changes as small as possible (Proj, objective 3; SG-02).
- **Source:** Proj; Dengue-news; GHOP-2025 5.4.2 and EMTS-2023 (mass casualty incident protocols).

---

## 6. Provenance by field

Because the CSVs intentionally omit status and source columns, this table records that information alongside each field.

| File | Field or content | Status | Source |
|---|---|---|---|
| `hospital.csv` | `hospital_type`, `hospital_category` | design_choice | Proj; GHOP-2025 (scope of the ICU-bed rule) |
| `hospital.csv` | `total_acute_beds` | to_be_sourced (empty) | none yet |
| `departments.csv` | `operating_hours` (both), `has_emergency_services` (ED) | sourced | GHOP-2025 5.4.2, 5.4.5 |
| `departments.csv` | `icu_bed_share_min`, `icu_bed_share_max` | sourced | GHOP-2025 5.4.5 |
| `departments.csv` | `beds` | to_be_sourced (empty) | none yet |
| `shifts.csv` | `start_time`, `end_time` (nurses) | sourced | FMT-2024; Bernama-2025 |
| `shifts.csv` | `duration_hours`, `crosses_midnight` | derived | from the times |
| `shifts.csv` | doctors on the same grid (`applies_to_role`) | scenario | no doctor pattern found |
| `staff.csv` | `role`, `home_dept`, `employment_type` | design_choice | Proj scope; full-time only |
| `staff_skills.csv` | `skill_name` | sourced | GHOP-2025 5.4.2, 5.4.5 |
| `staff_availability.csv` | all rows and weights | scenario | schema is a design_choice (Proj) |
| `leave_requests.csv` | all rows | scenario | schema is a design_choice (Proj, meeting finding) |
| `scheduling_rules.csv` | R001, R002 | sourced | Bernama-2025 |
| `scheduling_rules.csv` | R003 to R006 | to_be_sourced (empty, NOT ENFORCED) | none yet |
| `scheduling_rules.csv` | R007 to R009 | design_choice | Proj (PS1, meeting finding, availability) |
| `scheduling_rules.csv` | R010, R011 | derived | GHOP-2025 5.4.5 |
| `scheduling_rules.csv` | R012 threshold of 6 | sourced | SAGE-2024 |
| `scheduling_rules.csv` | R012 weight; R013 to R015 | scenario | Proj (SG-03, objective 3) |
| `calendar_factors.csv` | `day_of_week`, `is_weekend` | derived | from the date |
| `calendar_factors.csv` | `is_public_holiday`, `dengue_index` | to_be_sourced (empty) | official calendar; MOH dengue counts |
| `patient_demand.csv` | `icu_occupied_beds` | scenario | none |
| `patient_demand.csv` | `icu_admissions`; ED rows | to_be_sourced (empty or absent) | none yet |
| `patient_demand.csv` | `ed_total` (when ED rows exist) | derived | `ed_green` / 0.352 (HTAR-ED) |
| `staffing_requirements.csv` | ICU nurses, 1 per occupied bed | sourced | GHOP-2025 5.4.5 |
| `staffing_requirements.csv` | ICU doctors, ED nurses, ED doctors | scenario | none |
| `calibration_targets.csv` | all rows except `ed_total_per_day_approx` | sourced | section 4 |
| `calibration_targets.csv` | `ed_total_per_day_approx` | derived | 102 / 0.352 |
| `historical_schedules.csv` | all rows | scenario (simulated) | Proj |
| `historical_schedules.csv` | `violation_flag`, `violation_type` | derived | recomputed from the rules |
| `disruption_events.csv` | `sick_leave`, `emergency_leave` event types | design_choice | Proj objective 3 |
| `disruption_events.csv` | `mass_casualty_incident`, `demand_spike_dengue` event types | sourced | GHOP-2025 5.4.2, EMTS-2023; Dengue-news |
| `disruption_events.csv` | `staff_ids_affected`, `demand_multiplier` | scenario | none |

---

## 7. Source-to-file traceability

| File | Sourced content | Derived content | Left empty (no source yet) | Scenario or design choice |
|---|---|---|---|---|
| `hospital.csv` | ICU-bed rule scope (GHOP-2025) | none | total acute beds | hospital type and category |
| `departments.csv` | 24-hour operation; ICU bed share 3% to 5% (GHOP-2025) | ICU beds | ED and ICU beds | none |
| `shifts.csv` | nurse shift times (FMT-2024, Bernama-2025) | shift hours | doctor shift pattern | doctors on the nurse grid |
| `staff.csv` | none | none | other grades | roles, full-time only, 50 staff (Proj SG-02) |
| `staff_skills.csv` | triage and intensive care skills (GHOP-2025) | ED-only staff cannot cover ICU | skill levels, certificate expiry (dropped) | ICU-to-ED floating |
| `staff_availability.csv` | none | none | none | whole file; weights |
| `leave_requests.csv` | none | none | none | schema (Proj); leave density |
| `scheduling_rules.csv` | 42-hour week (Bernama-2025); night-shift threshold (SAGE-2024) | ICU skill rules (GHOP-2025) | rest hours, consecutive days and nights, ICU doctor weekly hours | rule structure; penalty weights |
| `calendar_factors.csv` | none | weekday, weekend flag | public holidays, dengue index | none |
| `patient_demand.csv` | none | `ed_total` formula (HTAR-ED) | ED series, ICU admissions | ICU occupied beds |
| `staffing_requirements.csv` | ICU nurse 1:1 (GHOP-2025) | none | ED ratios, doctor ratios, floors from MOH | ED nurses 3, ED doctors 1, ICU doctors 1 |
| `calibration_targets.csv` | all values (STAR, HTAR-ED, Wait-MOH, Wait-MM, IHH, Dengue-news, UPM-ICU, GHOP-2025) | total ED arrivals | none | none |
| `historical_schedules.csv` | violation categories (Proj, PS1) | all flags (recomputed) | none | whole file is simulated |
| `disruption_events.csv` | event types (Proj, Dengue-news, GHOP-2025) | none | none | affected staff, multipliers |

---

## 8. Open items

| Item | Needed for | Where to look |
|---|---|---|
| ED nurse and doctor staffing norms; ICU doctor norms | `staffing_requirements.csv` | MOH emergency and ICU operational policies; hospital contact |
| Doctor shift pattern; weekly hours for ICU doctors and other non-ED doctors | `shifts.csv`, rule R003 | MOH or public service circulars |
| Minimum rest, maximum consecutive days and nights | rules R004 to R006 | MOH or public service circulars |
| ED and total acute bed counts | `departments.csv`, `hospital.csv` | HF-2024 original; hospital-specific data |
| Public holiday dates; dengue index from MOH weekly counts | `calendar_factors.csv` | Official Malaysian calendar; MOH dengue data (Dengue-TS) |
| A daily ED demand series, including a Monday to Friday shape, and a mapping of the HTAR-ED time bands to the 07:00, 14:00 and 21:00 shift boundaries | `patient_demand.csv`, forecasting | The bands do not align with the shift boundaries, so a documented mapping is needed |
| ICU occupancy and admission rates | `patient_demand.csv` | MRIC reports; MOH ICU data |
| Whether the 42-hour exemption still applies in 2026 | R001, R002 | Latest Public Service Department or MOH circular |
| GHOP-2025 chapter 6 (staffing strategy, work attendance and leave) and section 5.6.6 (flexi working hours) | rules, shifts | Read the remainder of the PDF |
| MOH Health Facts 2024, EMTS-2023 and the Specialty Framework | all | Read the original PDFs, since only summaries were used |
| ICU-to-ED floating is not modelled in the feasibility check | validator | Extend the CP-SAT model if floating becomes part of the evaluation |