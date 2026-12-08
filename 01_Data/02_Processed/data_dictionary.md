# CampusShield SA — Data Dictionary & Governance Specification

`data_dictionary.md`

**Project:** CampusShield SA — Early-Warning & Risk-Mitigation Decision Support System for South African Higher Education

**Competition:** DIRISA Student Datathon Challenge 2026

## Executive Governance & Empirical Reconciliation Note

This master data dictionary governs all primary conflict datasets, relational organisational tables, screening flags, and consolidated financial damage records used in **CampusShield SA**. All row counts, missingness statistics, domain frequencies, and monetary totals in this specification were audited directly against the production pipeline outputs (`scad_events_clean.csv`, `scad_events_with_ops.csv`, `dhet_and_reference_clean.csv`, and `acled_sa_protests_clean.csv`) and the official `SCAD_33_Codebook.pdf`.

* **Primary Conflict Event Grain (`scad_events_clean.csv`):** **1 133 unique South African conflict events** (`61` variables) spanning `1990-01-01` to `2017-10-30`, filtered strictly to `sublocal == 1` to eliminate multi-location double-counting.

* **Relational Organisational Grain (`scad_events_with_ops.csv`):** **1 133 events × 175 variables** (`61` core/audit variables + `114` engineered OP features), matching **1 086 events** (`1990–2016`) and capturing **40 Domain 09 (Education) events** (`58` total actor/target mentions).

* **Financial Loss Benchmark (`dhet_and_reference_clean.csv`):** **61 verified institutional records** (`8` variables, `0%` missingness) across **51 unique standardised institutions** (`20` public universities across `30` records; `31` TVET colleges across `31` records), totaling **R345 781 504.97 ZAR** (`R336 448 327.97` for universities; `R9 333 177.00` for TVET colleges). *(Reconciliation note: An earlier preliminary draft cited 56 records totaling R344 046 846.13 ZAR prior to incorporating all 9 itemised university lines from the DHET 2021 Vandalisation Statement and exact TVET figures from Parliamentary Question 1021; the 61-record / R345.78M table represents the authoritative production release.)*

* **Secondary Protest & Riot Benchmark (`acled_sa_protests_clean.csv`):** **22 109 South Africa Protests & Riots events** (`39` variables) spanning `1997-01-09` to `2025-12-07` (`13 450` Protests + `8 659` Riots; `0` duplicate `event_id_cnty`), filtered from `34 984` regional / `24 120` South Africa rows, with `5` analyst screening-aid flags (`acled_edu_screen_flag`: `3 144`; `acled_higher_ed_screen_flag`: `2 022`; `acled_damage_wording_screen_flag`: `4 896`; `acled_edu_damage_screen_flag`: `583`; `acled_higher_ed_damage_screen_flag`: `412`).

## Section 1: Primary & Reference Datasets Inventory

### 1.1 Master Project Dataset Registry (10 Sources)

| # | Dataset / Reference Source | File / Source Identifier | Role & Lead | Temporal Span | Record & Schema Scope | Quantitative & Analytical Summary |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Primary SCAD South Africa Events** | `SCAD_South_Africa_Events.csv` → `scad_events_clean.csv` | Primary Conflict Event Table (Thembisa) | `1990-01-01` to `2017-10-30` (28 yrs) | **1 133** deduplicated events (`sublocal == 1`); **61** cleaned & audited columns (`48` raw + `13` derived) | Core geocoded protest, riot, strike, and violence records (`ccode = 560`). Includes ISO dates, raw/cleaned casualty & participant fields, and `13` audit/hygiene/screening columns. |
| 2 | **SCAD Education Candidate Subset** | `SCAD_South_Africa_Education_Candidates.csv` | Screening Benchmark Subset (Thembisa) | `1990–2017` | **20** candidate events (`candidate_list_flag == True`) | High-priority screening subset comprising **17** higher-education-context candidates and **3** contextual education-related candidates; all `20` link to OP Domain 09. |
| 3 | **SCAD Organisational Properties (OPs)** | `SCAD_OPs_South_Africa.csv` → `scad_events_with_ops.csv` | Relational Actor/Target Table (Elvin) | `1990–2016` (OPs) joined onto `1990–2017` events | **1 133** event rows × **175** columns (`114` engineered OP variables) | Wide `1 086`-row source pre-aggregated by `eventid` before joining 1:1. **1 086** events match OP records (`47` unmatched: `34` in 2017, `13` in 1990–2012). **40** events involve **Domain 09 (Education)**. |
| 4 | **Official SCAD Codebook Dictionary** | `SCAD_South_Africa_Data_Dictionary.csv` | Upstream Variable Specification | `1990–2017` | **31** official SCAD dictionary rows | Defines standard SCAD coding rules for `etype` (1–10), `escalation` (0–10), `repress` (0–2), `npart` (1–7), `issue1–3` (1–14), and sentinel codes (`-99`, `-88`, `-77`). |
| 5 | **Cleaned Multi-Sector Damage Dataset** | `dhet_and_reference_clean.csv` (`readme_dhet_and_reference_clean (1).docx`) | Consolidated Financial Loss Table (Ineza) | `1994–2021` (4 reporting windows) | **61** institutional records × **8** columns (`0` nulls); **51** unique institutions | Authoritative ZAR loss dataset totaling **R345 781 504.97 ZAR** across **30** university records (`20` unique universities) and **31** TVET college records (`31` unique TVETs). |
| 6 | **DHET 2014 Parliamentary Reply (Q1021)** | `DHET_2014_Parliamentary_Reply` (PDF Reference) | Official Parliamentary Loss Source (Ineza) | `1994–2014` (TVETs); `2005–2014` (Universities) | **38** positive-damage records extracted into `dhet_and_reference_clean.csv` | Contributes **R12 687 259.00 ZAR**: **31** TVET colleges totaling **R9 333 177.00** (`1994–2014`) and **7** universities totaling **R3 354 082.00** (`2005–2014`). |
| 7 | **SA News 2016 Property Damage Report** | `SA_News_2016_Report` (Government News Release) | #FeesMustFall Loss Source (Ineza) | `2015/16` academic unrest | **14** university records extracted into `dhet_and_reference_clean.csv` | Contributes **R300 302 848.58 ZAR** (~R300.30M) across `14` public universities, led by NWU (`R151.00M`), UKZN (`R82.00M`), and UWC (`R46.54M`). |
| 8 | **Heher Commission Report** | `Commission of Inquiry into Higher Education Report.pdf` (2017) | Macro-Contextual Financial Benchmark | `2015–2016` protest wave | Contextual aggregate range only (not row-level) | Cites **R500M–R600M** in broader higher-education infrastructure and operational damage; retained for macro context only and excluded from row summation to avoid double-counting. |
| 9 | **DHET 2021 Vandalisation Statement** | `DHET_2021_Vandalisation_Report` (Ministerial Reply) | Post-2016 Campus Damage Source (Ineza) | `2020/21` academic year | **9** itemised university records extracted into `dhet_and_reference_clean.csv` | Based on reports from `21` universities (`3` awaiting reports); publishes itemised costs for **9** universities totaling **R32 791 397.39 ZAR** (~R32.79M). The earlier 4-institution subset (`UKZN`, `CPUT`, `UFH`, `UJ`) sums to **R30 999 740.55** (`R31.00M`), while **CUT** (`R1 457 201.84`) ranks **3rd** ahead of `UFH` (`R468 000.00`) and `UJ` (`R202 826.30`); the true top 4 (`UKZN`, `CPUT`, `CUT`, `UFH`) account for **R32 254 116.09**. |
| 10 | **ACLED South Africa Protest & Riot Records** | `ACLED Data_2026-12-07_event_date_from_1997-01-01_event_date_to_2025-12-07.csv` → `acled_sa_protests_clean.csv` | Secondary Temporal Extension & Validation Stream | `1997-01-09` to `2025-12-07` (29 yrs) | **22 109** South Africa Protests & Riots × **39** columns (from `34 984` regional / `24 120` SA rows) | `13 450` Protests + `8 659` Riots (`0` duplicate `event_id_cnty`; `100%` within SA coordinate bounds). Includes `5` clearly labelled analyst screening aids for education/higher-education and damage wording. |

### 1.2 Empirical Breakdown of `dhet_and_reference_clean.csv` by Source & Sector

| `source_document` | `sector_type` | `timeframe_period` | Record Count (`n`) | Unique Institutions | Total Damage Cost (`ZAR`) | Share of Total Loss |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `SA_News_2016_Report` | `University` | `2015/16` | 14 | 14 | R300 302 848.58 | 86.85% |
| `DHET_2021_Vandalisation_Report` | `University` | `2020/21` | 9 | 9 | R32 791 397.39 | 9.48% |
| `DHET_2014_Parliamentary_Reply` | `University` | `2005-2014` | 7 | 7 | R3 354 082.00 | 0.97% |
| `DHET_2014_Parliamentary_Reply` | `TVET` | `1994-2014` | 31 | 31 | R9 333 177.00 | 2.70% |
| **Subtotal — Public Universities** | **`University`** | **`2005–2021`** | **30** | **20** | **R336 448 327.97** | **97.30%** |
| **Subtotal — TVET Colleges** | **`TVET`** | **`1994–2014`** | **31** | **31** | **R9 333 177.00** | **2.70%** |
| **GRAND TOTAL** | **All Sectors** | **`1994–2021`** | **61** | **51** | **R345 781 504.97** | **100.00%** |

## Section 2: Data Schemas & Variable Specifications

### 2.1 Primary Event & Audit-Lineage Variables (`SCAD_South_Africa_Events.csv` → `scad_events_clean.csv`)

All **1 133 rows** in `scad_events_clean.csv` represent unique primary South African events (`ccode = 560`, `sublocal = 1`). Below is the complete specification of all **54 non-screening columns** (with the remaining **7 screening columns** detailed in Table 2.2).

| Variable Name | Data Type | Non-Null (`n`) | Missing (`n` / `%`) | Unique Values | Domain / Valid Range | Operational Definition & Governance Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `eventid` | `int64` | 1 133 | 0 (0.00%) | 1 133 | `5600001` – `5601133` | **Primary Key.** Unique SCAD event identifier (`560` country prefix + sequential event number). Joins 1:1 with `scad_events_with_ops.csv`. |
| `id` | `float64` | 1 133 | 0 (0.00%) | 1 133 | `1.0` – `1133.0` | Sequential within-country event index (`1` to `1 133`). |
| `ccode` | `int64` | 1 133 | 0 (0.00%) | 1 | `560` | Correlates of War (COW) numeric country code for South Africa. |
| `countryname` | `string` | 1 133 | 0 (0.00%) | 1 | `"South Africa"` | Standardised country name. |
| `startdate` | `string (ISO)` | 1 133 | 0 (0.00%) | 988 | `1990-01-01` to `2017-10-30` | Parsed ISO-8601 (`YYYY-MM-DD`) event start date constructed from `styr`, `stmo`, `stday`. |
| `enddate` | `string (ISO)` | 1 133 | 0 (0.00%) | 999 | `1990-01-19` to `2017-10-30` | Parsed ISO-8601 (`YYYY-MM-DD`) event end date constructed from `eyr`, `emo`, `eday`. |
| `duration` | `int64` | 1 133 | 0 (0.00%) | 53 | `1` – `153` days | Reported SCAD event duration in days (`median = 1`, `mean = 4.26`). Audited against `duration_calculated`. |
| `stday` | `int64` | 1 133 | 0 (0.00%) | 31 | `1` – `31` | Calendar start day of month. |
| `stmo` | `int64` | 1 133 | 0 (0.00%) | 12 | `1` – `12` | Calendar start month (`1 = Jan` … `12 = Dec`). |
| `styr` | `int64` | 1 133 | 0 (0.00%) | 28 | `1990` – `2017` | Calendar start year. |
| `eday` | `int64` | 1 133 | 0 (0.00%) | 31 | `1` – `31` | Calendar end day of month. |
| `emo` | `int64` | 1 133 | 0 (0.00%) | 12 | `1` – `12` | Calendar end month. |
| `eyr` | `int64` | 1 133 | 0 (0.00%) | 28 | `1990` – `2017` | Calendar end year. |
| `etype` | `int64` | 1 133 | 0 (0.00%) | 10 | `1` – `10` | Event type code: `1` Organised Demo (`208`), `2` Spontaneous Demo (`174`), `3` Organised Riot (`13`), `4` Spontaneous Riot (`144`), `5` General Strike (`22`), `6` Limited Strike (`166`), `7` Pro-Gov Violence (`14`), `8` Anti-Gov Violence (`29`), `9` Extra-Gov Violence (`360`), `10` Intra-Gov Violence (`3`). |
| `escalation` | `float64` | 1 133 | 0 (0.00%) | 10 | `0.0` – `10.0` | Indicates whether an event escalated into a higher-intensity `etype` (`0.0` = no escalation [`988` events, `87.20%`]; `1.0–10.0` = target `etype` code [`145` events, `12.80%`]). |
| `actor1` | `string` | 1 133 | 0 (0.00%) | 405 | Free-text entity | Primary initiating actor group (e.g., `"University students"`, `"Workers"`, `"Anti-apartheid protesters"`). |
| `actor2` | `string` | 95 | 1 038 (91.62%) | 78 | Free-text entity | Secondary initiating actor group (null when single-actor event). |
| `actor3` | `string` | 20 | 1 113 (98.23%) | 16 | Free-text entity | Tertiary initiating actor group. |
| `target1` | `string` | 1 132 | 1 (0.09%) | 422 | Free-text entity | Primary target of the event (government body, university, company, or rival group). |
| `target2` | `string` | 113 | 1 020 (90.03%) | 77 | Free-text entity | Secondary target of the event. |
| `cgovtarget` | `int64` | 1 133 | 0 (0.00%) | 2 | `{0, 1}` | Binary indicator for central/national government target (`1` = Yes [`274`], `0` = No [`859`]). |
| `rgovtarget` | `int64` | 1 133 | 0 (0.00%) | 2 | `{0, 1}` | Binary indicator for regional/provincial/municipal government target (`1` = Yes [`85`], `0` = No [`1 048`]). |
| `npart` | `float64` | 544 | 589 (51.99%) | 7 | `1.0` – `7.0` (ordered tiers) | **Cleaned** participant magnitude tier (`1`: `<10` [`49`]; `2`: `10–100` [`58`]; `3`: `101–1 000` [`167`]; `4`: `1 001–10 000` [`162`]; `5`: `10 001–100 000` [`78`]; `6`: `100 001–1 000 000` [`21`]; `7`: `>1 000 000` [`9`]). **589 `-99` codes converted to `NaN`.** |
| `ndeath` | `float64` | 1 128 | 5 (0.44%) | 63 | `0.0` – `1 132.0` | **Cleaned** fatality count (`7 592` total recorded deaths across `1 128` valid events). **5 negative sentinel codes (`3` `-88` unknown small `<10`, `2` `-77` unknown large `>=10`) converted to `NaN`.** |
| `repress` | `int64` | 1 133 | 0 (0.00%) | 3 | `{0, 1, 2}` | State repression level: `0` = None (`942`, `83.14%`), `1` = Non-lethal repression (`143`, `12.62%`), `2` = Lethal repression (`48`, `4.24%`). |
| `elocal` | `string` | 1 133 | 0 (0.00%) | 375 | Free-text place | Specific locality/city/campus string reported in newswire source. |
| `ilocal` | `string` | 1 133 | 0 (0.00%) | 298 | Standardised place | Standardised geocoded locality name used for coordinate assignment. |
| `sublocal` | `int64` | 1 133 | 0 (0.00%) | 1 | `{1}` | Sub-location sequence index. Filtered strictly to `sublocal == 1` (`100%`) to prevent multi-site duplication. |
| `locnum` | `float64` | 1 120 | 13 (1.15%) | 7 | `1.0` – `7.0` | **Cleaned categorical locality type** (`1` = Capital city, `2` = Other major urban area >100k, `3` = Rural, `4` = Multiple urban areas, `5` = Multiple rural areas, `6` = Province/region only, `7` = Nationwide; `13` `-99` unknown codes converted to `NaN`). Not a count of locations. |
| `gislocnum` | `float64` | 1 120 | 13 (1.15%) | 8 | `1.0` – `11.0` | **Cleaned GIS locality category** corresponding to the geocoded location classification (`13` `-99` unknown codes converted to `NaN`). Not a count of GIS-resolved coordinates. |
| `issue1` | `int64` | 1 133 | 0 (0.00%) | 14 | `1` – `14` | Primary issue code: `1` Elections (`53`), `2` Economy/Jobs (`238`), `3` Food/Water/Subsistence (`37`), `4` Environmental Degradation (`2`), `5` Ethnic Discrimination (`240`), `6` Religious (`7`), `7` **Education (`22`)**, `8` Foreign Affairs (`68`), `9` Domestic War/Violence (`30`), `10` Human Rights/Democracy (`118`), `11` Pro-Gov (`12`), `12` Economic Resources (`61`), `13` **Other (`126`)**, `14` **Unknown, not-specified (`119`)**. |
| `issue2` | `float64` | 121 | 1 012 (89.32%) | 12 | `1.0` – `14.0` | Secondary issue code (`3` events carry `issue2 == 7` [Education]). |
| `issue3` | `float64` | 13 | 1 120 (98.85%) | 6 | `2.0` – `14.0` | Tertiary issue code (`0` events carry `issue3 == 7` [Education]). |
| `issuenote` | `string` | 1 133 | 0 (0.00%) | 1 077 | Narrative text | Qualitative newswire summary of event actors, triggers, tactics, and reported impacts. |
| `nsource` | `string` | 1 132 | 1 (0.09%) | 6 | `0`, `1`, `AFP`, `AP`, `Both`, `both` | Newswire source indicator/agency (`0`: `497`, `1`: `363`, `AFP`: `143`, `Both`/`both`: `73`, `AP`: `56`). |
| `notes` | `string` | 262 | 871 (76.88%) | 154 | Coder remarks | Supplemental SCAD coder notes on date precision, fatality estimates, or source ambiguity. |
| `female_event` | `int64` | 1 133 | 0 (0.00%) | 2 | `{0, 1}` | Binary indicator for women-led or gender-focused event (`1` = Yes [`12`], `0` = No [`1 121`]). |
| `lgtbq_issue` | `int64` | 1 133 | 0 (0.00%) | 2 | `{0, 1}` | Binary indicator for LGBTQ+ issue involvement (`1` = Yes [`2`], `0` = No [`1 131`]). |
| `coder` | `string` | 1 133 | 0 (0.00%) | 8 | Coder initials | SCAD dataset coder identifier. |
| `acd_questionable` | `int64` | 1 133 | 0 (0.00%) | 2 | `{0, 1}` | Indicator for whether event overlaps an Armed Conflict Dataset (ACD) episode (`1` = Yes [`1`], `0` = No [`1 132`]). |
| `latitude` | `float64` | 1 133 | 0 (0.00%) | 269 | `-34.5323` to `-22.2167` | WGS84 decimal latitude (`100%` within valid South African bounding box). |
| `longitude` | `float64` | 1 133 | 0 (0.00%) | 268 | `18.4233` to `32.1228` | WGS84 decimal longitude (`100%` within valid South African bounding box). |
| `geo_comments` | `string` | 48 | 1 085 (95.76%) | 22 | Geocoding notes | Geocoding precision remarks for sub-national or approximate centroids. |
| `location_precision` | `string` | 131 | 1 002 (88.44%) | 1 | `{"no"}` | Raw SCAD flag marking events where exact point precision is not confirmed (`"no"` for `131` events). |
| `npart_raw` | `int64` | 1 133 | 0 (0.00%) | 8 | `{-99, 1..7}` | Uncleaned raw `npart` preserved for audit traceability (`589` `-99` sentinel codes). |
| `ndeath_raw` | `int64` | 1 133 | 0 (0.00%) | 65 | `{-88, -77, 0..1132}` | Uncleaned raw `ndeath` preserved for audit traceability (`3` `-88` and `2` `-77` sentinel codes). |
| `locnum_raw` | `int64` | 1 133 | 0 (0.00%) | 8 | `{-99, 1..7}` | Uncleaned raw `locnum` preserved for audit traceability (`13` `-99` codes). |
| `gislocnum_raw` | `int64` | 1 133 | 0 (0.00%) | 9 | `{-99, 1..11}` | Uncleaned raw `gislocnum` preserved for audit traceability (`13` `-99` codes). |
| `duration_calculated` | `int64` | 1 133 | 0 (0.00%) | 53 | `1` – `153` days | Inclusive calendar duration computed as `(enddate - startdate).days + 1` (`median = 1`, `mean = 4.26`). |
| `duration_mismatch_flag` | `bool` | 1 133 | 0 (0.00%) | 2 | `{True: 3, False: 1130}` | Flags `3` records (`eventid` `5600990`, `5601006`, `5601013`) where `duration != duration_calculated`. |
| `coordinate_valid_flag` | `bool` | 1 133 | 0 (0.00%) | 1 | `{True: 1133}` | Confirms non-null numeric latitude (`[-90, 90]`) and longitude (`[-180, 180]`) for `100%` of records. |
| `sa_bounds_flag` | `bool` | 1 133 | 0 (0.00%) | 1 | `{True: 1133}` | Confirms all `1 133` coordinates fall inside South Africa's geographic bounding envelope. |
| `duplicate_narrative_flag` | `bool` | 1 133 | 0 (0.00%) | 2 | `{True: 2, False: 1131}` | Flags the 1995 duplicate-narrative pair (`eventid` `5600387` and `5600388`). |
| `duplicate_review_note` | `string` | 2 | 1 131 (99.82%) | 1 | Audit string | Populated on `5600387` and `5600388`: `"Identical event attributes except identifiers; manual verification required"`. |

### 2.2 Derived Screening Flags & Review Notes (`scad_events_clean.csv`)

These **7 derived governance columns** operationalise education-sector scoping and physical-damage keyword triage across all **1 133 events** (`0%` missingness).

| Variable Name | Data Type | Non-Null (`n`) | Empirical Value Distribution | Purpose & Analytical Interpretation |
| :--- | :--- | :--- | :--- | :--- |
| `education_candidate_flag` | `bool` | 1 133 | `False`: **1 113** (98.23%)  `True`: **20** (1.77%) | Identifies the **20** events included in `SCAD_South_Africa_Education_Candidates.csv` via lexical/domain screening. All `20` also match OP Domain 09 (`ops_dom09_any == 1`). |
| `education_candidate_type` | `string` | 1 133 | `"Not selected in initial screening"`: **1 113**  `"Higher-education-context candidate – review narrative"`: **17**  `"Contextual education-related candidate – review scope"`: **3** | Classifies the `20` screened education candidates by institutional scope (`17` direct higher-education/university contexts vs. `3` broader education-sector contexts). |
| `damage_wording_screen_flag` | `bool` | 1 133 | `False`: **1 087** (95.94%)  `True`: **46** (4.06%) | Deterministic lexical screening aid detecting property-damage, arson, vandalism, or destruction keywords in `issuenote`/`notes` (`3` of the `20` education candidates and `5` of the `40` OP Domain 09 events trigger `True`). **Not a ground-truth damage label.** |
| `damage_wording_review_note` | `string` | 1 133 | `"No matching wording identified; this does not establish that no damage occurred."`: **1 087**  `"Potential damage-related wording in narrative/coder notes; manually verify."`: **46** | Explicit interpretive guardrail accompanying `damage_wording_screen_flag` to prevent false-negative assumptions when newswire summaries omit property loss details. |
| `education_issue_code_flag` | `bool` | 1 133 | `False`: **1 108** (97.79%)  `True`: **25** (2.21%) | Flags events where `issue1 == 7` (`22`), `issue2 == 7` (`3`), or `issue3 == 7` (`0`) (`22 + 3 + 0 = 25`, official SCAD Education issue code). |
| `candidate_list_flag` | `bool` | 1 133 | `False`: **1 113** (98.23%)  `True`: **20** (1.77%) | Cross-reference indicator confirming membership in `SCAD_South_Africa_Education_Candidates.csv` (aligned 1:1 with `education_candidate_flag`). |
| `education_review_flag` | `bool` | 1 133 | `False`: **1 102** (97.26%)  `True`: **31** (2.74%) | Union screening flag (`candidate_list_flag OR education_issue_code_flag`), capturing **31** total education-relevant events for manual analyst review (`screening_review_queue.csv`). |

### 2.3 Organisational Properties Variables (`SCAD_OPs_South_Africa.csv` → `scad_events_with_ops.csv`)

#### A. Raw Wide-Format Source Columns (`SCAD_OPs_South_Africa.csv`, `1 086` Rows × `53` Columns)

`SCAD_OPs_South_Africa.csv` is already structured in wide event-level format at **1 row per unique `eventid`** (`1 086` rows, `0` duplicate `eventid`s, `1990–2016`), carrying SCAD event metadata alongside actor/target organisation IDs and coherence indicators:

| Raw Variable(s) | Data Type & Role | Description & Domain Mapping |
| :--- | :--- | :--- |
| `eventid` | Primary / Join Key (`int64`) | Unique SCAD event identifier (`1 086` unique values; joins 1:1 onto `SCAD_South_Africa_Events.csv`). |
| `actor1id`, `actor2id`, `actor3id` | `string` (Actor Org IDs) | SCAD-OPs initiating actor organisation codes formatted as `560.<domain>.<org>` (plus negative non-organisational special codes, e.g. `-517`, `-2`). `560.09.*` = **Domain 09 (Education)**. |
| `target1id`, `target2id` | `string` (Target Org IDs) | SCAD-OPs target organisation codes formatted as `560.<domain>.<org>` (plus negative non-organisational special codes, e.g. `-200`, `-666`). `560.09.*` = **Domain 09 (Education)**. |
| `actor1coherent`, `actor2coherent`, `actor3coherent` | `float64` (`{0.0, 1.0, NaN}`) | Binary organisational coherence indicators for each initiating actor slot (`1.0` = formal/coherent organisation, `0.0` = informal/ad-hoc). |
| `target1coherent`, `target2coherent` | `float64` (`{0.0, 1.0, NaN}`) | Binary organisational coherence indicators for each target slot (`1.0` = formal/coherent organisation, `0.0` = informal/ad-hoc). |
| Shared event fields (`ccode`, `year`, `etype`, `startdate`–`duration`, `actor1`–`target2`, `npart`, `ndeath`, `latitude`, `longitude`, `eventid_link_note`, etc.) | Contextual Event Fields | Event metadata duplicated from SCAD v3.3 (`1990–2016`) plus `eventid_link_note` documenting 1:1 `eventid` linkage. |

#### B. Engineered Event-Level OP Variables in `scad_events_with_ops.csv` (114 Added Columns, N = 1 133)

Elvin's relational aggregation pipeline appends **114 engineered variables** (`12` summary/coherence metrics + `102` domain-level indicators across `17` active domains `dom01`–`dom09` and `dom11`–`dom18`; Domain 10 has zero occurrences in South Africa and is omitted).

| Variable / Pattern | Data Type | Non-Null (`n`) | Missing (`n` / `%`) | Empirical Distribution & Operational Definition |
| :--- | :--- | :--- | :--- | :--- |
| `has_ops_match` | `int64` | 1 133 | 0 (0.00%) | Binary join indicator: `1` = matched to `SCAD_OPs_South_Africa.csv` (**1 086** events, `1990–2016`), `0` = no OP record (**47** events: `34` in 2017, `13` in 1990–2012). |
| `ops_linked_records` | `int64` | 1 133 | 0 (0.00%) | Number of aggregated OP event rows linked (`1` for `1 086` matched events; `0` for `47` unmatched events). |
| `ops_actor_org_count` | `int64` | 1 133 | 0 (0.00%) | Count of valid initiating actor `560.*` organisations (`0`: `48`, `1`: `994`, `2`: `72`, `3`: `19`). |
| `ops_target_org_count` | `int64` | 1 133 | 0 (0.00%) | Count of valid target `560.*` organisations (`0`: `99`, `1`: `945`, `2`: `89`). |
| `ops_total_org_count` | `int64` | 1 133 | 0 (0.00%) | Combined valid actor + target `560.*` organisations per event (`0`: `47`, `1`: `48`, `2`: `886`, `3`: `112`, `4`: `38`, `5`: `2`). |
| `ops_actor_domain_mentions` | `int64` | 1 133 | 0 (0.00%) | Total domain tags assigned across initiating actors (`0`: `48`, `1`: `994`, `2`: `72`, `3`: `19`). |
| `ops_target_domain_mentions` | `int64` | 1 133 | 0 (0.00%) | Total domain tags assigned across target organisations (`0`: `99`, `1`: `945`, `2`: `89`). |
| `ops_total_domain_mentions` | `int64` | 1 133 | 0 (0.00%) | Total OP domain mentions per event (`0`: `47`, `1`: `48`, `2`: `886`, `3`: `112`, `4`: `38`, `5`: `2`). |
| `ops_unique_domain_count` | `int64` | 1 133 | 0 (0.00%) | Distinct organisational domains represented per event (`0`: `47`, `1`: `313`, `2`: `710`, `3`: `55`, `4`: `8`). |
| `ops_actor_mean_coherence` | `float64` | 1 086 | 47 (4.15%) | Mean actor coherence score (`0.0`: `774`, `0.33`: `3`, `0.50`: `25`, `0.67`: `4`, `1.0`: `280`; `NaN` for `47` unmatched events). |
| `ops_target_mean_coherence` | `float64` | 1 086 | 47 (4.15%) | Mean target coherence score (`0.0`: `711`, `0.50`: `38`, `1.0`: `337`; `NaN` for `47` unmatched events). |
| `ops_any_coherent` | `int64` | 1 133 | 0 (0.00%) | Binary flag indicating at least one formal/coherent actor or target (`1`: **537** events [47.40%], `0`: **596** events [52.60%]). |
| `ops_dom09_actor_cnt` | `int64` | 1 133 | 0 (0.00%) | **Domain 09 (Education)** actor mention count per event (`0`: `1 098`, `1`: `34`, `2`: `1`; **36** total actor mentions). |
| `ops_dom09_target_cnt` | `int64` | 1 133 | 0 (0.00%) | **Domain 09 (Education)** target mention count per event (`0`: `1 111`, `1`: `22`; **22** total target mentions). |
| `ops_dom09_any_cnt` | `int64` | 1 133 | 0 (0.00%) | Combined **Domain 09 (Education)** mention count (`0`: `1 093`, `1`: `22`, `2`: `18`; **58** total mentions). |
| `ops_dom09_actor` | `int64` | 1 133 | 0 (0.00%) | Binary flag: `1` if any initiating actor belongs to **Domain 09 (Education)** (**35** events, `3.09%`). |
| `ops_dom09_target` | `int64` | 1 133 | 0 (0.00%) | Binary flag: `1` if any target belongs to **Domain 09 (Education)** (**22** events, `1.94%`). |
| `ops_dom09_any` | `int64` | 1 133 | 0 (0.00%) | **Primary Education Domain Flag:** `1` if **Domain 09 (Education)** appears as actor or target (**40** events, `3.53%`; captures all `20` `education_candidate_flag` events plus `20` additional education-linked events). |
| `ops_dom{XX}_{role}_cnt` & `ops_dom{XX}_{role}` | `int64` | 1 133 | 0 (0.00%) | Parallel 6-column blocks (`_actor_cnt`, `_target_cnt`, `_any_cnt`, `_actor`, `_target`, `_any`) for all remaining active SCAD OP domains (`XX` ∈ `{01..08, 11..18}`). |

#### C. Empirical Domain Frequency Distribution Across `scad_events_with_ops.csv` (N = 1 133)

| OP Domain Code | Events (Any Role) | Events (Actor) | Events (Target) | Total Mentions (Any) | Actor Mentions | Target Mentions |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Domain 01` | 240 | 5 | 239 | 246 | 5 | 241 |
| `Domain 02` | 46 | 1 | 45 | 46 | 1 | 45 |
| `Domain 03` | 87 | 14 | 76 | 92 | 14 | 78 |
| `Domain 04` | 263 | 211 | 165 | 394 | 225 | 169 |
| `Domain 05` | 81 | 75 | 6 | 91 | 85 | 6 |
| `Domain 06` | 6 | 1 | 6 | 7 | 1 | 6 |
| `Domain 07` | 328 | 298 | 79 | 409 | 329 | 80 |
| `Domain 08` | 184 | 10 | 180 | 203 | 10 | 193 |
| **`Domain 09 (Education)`** | **40** | **35** | **22** | **58** | **36** | **22** |
| `Domain 10` *(Absent in SA)* | 0 | 0 | 0 | 0 | 0 | 0 |
| `Domain 11` | 51 | 25 | 33 | 60 | 25 | 35 |
| `Domain 12` | 156 | 131 | 107 | 239 | 132 | 107 |
| `Domain 13` | 64 | 60 | 5 | 70 | 64 | 6 |
| `Domain 14` | 33 | 9 | 24 | 35 | 11 | 24 |
| `Domain 15` | 189 | 113 | 86 | 202 | 116 | 86 |
| `Domain 16` | 2 | 0 | 2 | 2 | 0 | 2 |
| `Domain 17` | 30 | 13 | 19 | 33 | 13 | 20 |
| `Domain 18` | 130 | 128 | 3 | 131 | 128 | 3 |

### 2.4 Cleaned External Reference Schema (`dhet_and_reference_clean.csv`, N = 61)

| Variable Name | Data Type | Non-Null (`n`) | Missing (`n` / `%`) | Unique Values | Domain / Valid Values | Operational Definition & Governance Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `source_document` | `string` | 61 | 0 (0.00%) | 3 | `DHET_2014_Parliamentary_Reply` (`38`)  `SA_News_2016_Report` (`14`)  `DHET_2021_Vandalisation_Report` (`9`) | Canonical provenance key identifying the official parliamentary or government publication from which the monetary record was extracted. |
| `timeframe_period` | `string` | 61 | 0 (0.00%) | 4 | `1994-2014` (`31` TVETs)  `2015/16` (`14` Universities)  `2020/21` (`9` Universities)  `2005-2014` (`7` Universities) | Reporting window covered by the source disclosure. Multi-year cumulative windows (`1994-2014`, `2005-2014`) must not be treated as single-year rates. |
| `institution_raw` | `string` | 61 | 0 (0.00%) | 59 | Verbatim source label | Exact institutional name or shorthand as published in the original source (e.g., `"North West"`, `"Wits"`, `"Univen"`, `"Buffalo"`). |
| `institution_std` | `string` | 61 | 0 (0.00%) | 51 | Canonical institution name | Standardised official institutional name resolved via `institution_map` (`20` unique public universities + `31` unique TVET colleges). |
| `institution_code` | `string` | 61 | 0 (0.00%) | 51 | Standardised acronym / code | Canonical join key resolved via `institution_code_map` (e.g., `NWU`, `UKZN`, `UWC`, `CPUT`, `UFH`, `UJ`, `TVET-COASTAL`). |
| `sector_type` | `string` | 61 | 0 (0.00%) | 2 | `TVET` (`31` records)  `University` (`30` records) | Post-School Education and Training (PSET) sub-sector classification (`University` = public universities; `TVET` = Technical and Vocational Education and Training colleges). |
| `damage_cost_zar` | `float64` | 61 | 0 (0.00%) | 58 | `R1 200.00` – `R151 000 000.00` | Nominal reported physical infrastructure/property damage cost in South African Rand (`ZAR`). Sum = **R345 781 504.97 ZAR** (`median = R234 600.00`, `mean = R5 668 549.26`). |
| `notes` | `string` | 61 | 0 (0.00%) | 25 | Qualitative context | Source-specific audit remarks detailing incident nature (e.g., arson, classroom vandalism, repair completion status, Parliamentary Question 1021 reference). |

### 2.5 Cleaned South Africa ACLED Protest & Riot Schema (`acled_sa_protests_clean.csv`, N = 22 109)

Filtered from **34 984** Southern Africa regional rows (`ACLED Data_2026-12-07_event_date_from_1997-01-01_event_date_to_2025-12-07.csv`) strictly to South Africa (`24 120` rows where `country == "South Africa"` and `iso == 710`), then subset to demonstration and riot events (**22 109 rows × 39 columns**: `13 450` `Protests` + `8 659` `Riots`; `0` duplicate `event_id_cnty`; `100%` within South Africa coordinate bounds; `1 832` total recorded fatalities, max `34`).

#### A. Key Raw ACLED Columns Retained in `acled_sa_protests_clean.csv`

| Variable Name | Data Type | Non-Null (`n`) | Missing (`n` / `%`) | Unique Values | Domain / Empirical Summary |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `event_id_cnty` | `string` | 22 109 | 0 (0.00%) | 22 109 | **Primary Key.** Unique ACLED country event identifier (`0` duplicates). |
| `event_date` | `string (ISO)` | 22 109 | 0 (0.00%) | 5 761 | Parsed ISO-8601 (`YYYY-MM-DD`) date spanning `1997-01-09` to `2025-12-07` (`0` year mismatches vs `year`). |
| `year` | `int64` | 22 109 | 0 (0.00%) | 29 | Calendar event year (`1997` – `2025`). |
| `disorder_type` | `string` | 22 109 | 0 (0.00%) | 3 | `Demonstrations` (`19 543`), `Political violence` (`2 501` Mob violence), `Political violence; Demonstrations` (`65`). |
| `event_type` | `string` | 22 109 | 0 (0.00%) | 2 | `Protests` (`13 450`, `60.83%`) and `Riots` (`8 659`, `39.17%`). |
| `sub_event_type` | `string` | 22 109 | 0 (0.00%) | 5 | `Peaceful protest` (`12 786`), `Violent demonstration` (`6 158`), `Mob violence` (`2 501`), `Protest with intervention` (`599`), `Excessive force against protesters` (`65`). |
| `actor1` | `string` | 22 109 | 0 (0.00%) | 36 | Primary initiating actor (e.g., `Protesters (South Africa)`, `Rioters (South Africa)`). |
| `assoc_actor_1` | `string` | 11 885 | 10 224 (46.24%) | 1 533 | Associated actor(s) (e.g., `Students (South Africa)`, unions, civic groups). |
| `admin1` | `string` | 22 109 | 0 (0.00%) | 9 | All `9` South African provinces. |
| `location` | `string` | 22 109 | 0 (0.00%) | 1 535 | Event locality/campus/township name. |
| `latitude` | `float64` | 22 109 | 0 (0.00%) | 1 474 | WGS84 decimal latitude (`-34.7068` to `-22.2233`). |
| `longitude` | `float64` | 22 109 | 0 (0.00%) | 1 483 | WGS84 decimal longitude (`16.8722` to `32.7560`). |
| `fatalities` | `int64` | 22 109 | 0 (0.00%) | 12 | Reported fatalities (`0` – `34`; `1 832` total). |
| `notes` | `string` | 22 109 | 0 (0.00%) | 21 115 | Event narrative description used alongside `actor1`, `assoc_actor_1`, and `location` for lexical screening. |

#### B. Derived ACLED Hygiene & Analyst Screening-Aid Columns (8 Added Columns)

> **Governance Guardrail:** All `5` keyword flags below are deterministic **analyst screening aids only** — never verified ground-truth labels, confirmed university damage events, or Sasria insurance claims.

| Variable Name | Data Type | Non-Null (`n`) | Empirical Value Distribution | Purpose & Analytical Interpretation |
| :--- | :--- | :--- | :--- | :--- |
| `acled_is_demonstration_disorder` | `bool` | 22 109 | `True`: **19 608** (88.69%)  `False`: **2 501** (11.31%) | `True` where `disorder_type` contains `"Demonstrations"`; `False` isolates `2 501` `Mob violence` riots coded under `Political violence`. |
| `coordinate_valid_flag` | `bool` | 22 109 | `True`: **22 109** (100.00%) | Confirms non-null numeric latitude (`[-90, 90]`) and longitude (`[-180, 180]`). |
| `sa_bounds_flag` | `bool` | 22 109 | `True`: **22 109** (100.00%) | Confirms all `22 109` coordinates fall inside South Africa's geographic envelope (`lat [-35, -22]`, `lon [16, 33]`). |
| `acled_edu_screen_flag` | `bool` | 22 109 | `True`: **3 144** (14.22%)  `False`: **18 965** (85.78%) | **Screening aid:** Broad education/student/campus/TVET/NSFAS/tuition-fee/student-residence keyword match across `actor1`, `assoc_actor_1`, `location`, and `notes` (`2 052` Protests, `1 092` Riots). |
| `acled_higher_ed_screen_flag` | `bool` | 22 109 | `True`: **2 022** (9.15%)  `False`: **20 087** (90.85%) | **Screening aid:** Higher-education/university/TVET/NSFAS/campus-specific keyword subset excluding generic standalone `"student(s)"` to help separate PSET unrest from general school protests. |
| `acled_damage_wording_screen_flag` | `bool` | 22 109 | `True`: **4 896** (22.14%)  `False`: **17 213** (77.86%) | **Screening aid:** Property-damage, arson, vandalism, burning, looting, or destruction wording detected in `actor1`, `assoc_actor_1`, `location`, or `notes`. |
| `acled_edu_damage_screen_flag` | `bool` | 22 109 | `True`: **583** (2.64%)  `False`: **21 526** (97.36%) | **Screening aid:** Intersection `acled_edu_screen_flag AND acled_damage_wording_screen_flag`. |
| `acled_higher_ed_damage_screen_flag` | `bool` | 22 109 | `True`: **412** (1.86%)  `False`: **21 697** (98.14%) | **Screening aid:** Intersection `acled_higher_ed_screen_flag AND acled_damage_wording_screen_flag`. |

## Section 3: Transformation Rules & Data Hygiene Protocol

### 3.1 Rule 1: Deduplication via `sublocal == 1`

* **Problem:** In raw SCAD tables, geographically dispersed protests or multi-campus campaigns generate multiple sub-location rows sharing the same `eventid` (`sublocal = 1, 2, ...`). Aggregating raw rows without filtering inflates event counts, fatalities (`ndeath`), and duration totals.

* **Protocol:** Filter strictly for `sublocal == 1` prior to all event-level modelling and relational joins (`1 133` unique events retained; `100%` of records in `scad_events_clean.csv` satisfy `sublocal == 1`). Locality type is preserved via `locnum` and `gislocnum`.

### 3.2 Rule 2: Event-Level Pre-Aggregation & Relational Join for `SCAD_OPs`

* **Problem:** Joining `SCAD_OPs_South_Africa.csv` directly without verifying unique `eventid` grain risks Cartesian row inflation if multi-row OP extracts are encountered, while leaving unmatched events unflagged or zero-filling coherence averages biases downstream models.

* **Protocol:** Maintain `SCAD_OPs_South_Africa.csv` (`1 086` rows × `53` columns, already structured wide at `1` row per unique `eventid` with `0` duplicates) as a separate source table, explicitly group by `eventid` (`ops_agg_v2`), and engineer `114` event-level organisational counts, domain flags (`ops_dom01_*`–`ops_dom18_*`), and coherence averages before executing a `validate="one_to_one"` left join onto `scad_events_clean.csv`.

* **Verification:** `scad_events_with_ops.csv` preserves exact 1:1 row cardinality (**1 133 rows**), linking **1 086 events** (`1990–2016`) with zero `NaN`s on matched rows, and assigning `has_ops_match = 0` (with zero-filled domain counts and `NaN` coherence means) to the **47 unmatched events** (`34` occurring in 2017 after OP coverage ends and `13` in 1990–2012).

### 3.3 Rule 3: Institutional Name Standardisation Pipeline

* **Problem:** Parliamentary replies, ministerial statements, and media tables refer to identical institutions using inconsistent regional shorthands, acronyms, or pre-merger names (e.g., `"North West"` vs. `"NWU"`, `"Wits"`, `"Univen"`, `"Nelson Mandela Metropolitan University"`, and abbreviated TVET names such as `"Buffalo"` or `"Coastal"`).

* **Protocol:** Apply deterministic lookup dictionaries (`institution_map` and `institution_code_map`) to normalise all `59` raw institutional strings (`institution_raw`) into `51` canonical institutional names (`institution_std`) and standardised keys (`institution_code`), assigning `TVET-<SLUG>` identifiers to all `31` TVET colleges and official acronyms (`NWU`, `UKZN`, `UWC`, `CPUT`, `UFH`, `UJ`, `NMMU`, etc.) to all `20` universities.

### 3.4 Rule 4: Audit of SCAD Unknown Sentinel Codes, Date Mismatches & 1995 Duplicate Pair

* **Sentinel Negative Code Sanitisation:** Per `SCAD_33_Codebook.pdf` (p. 6), SCAD encodes unknown numeric values as negative integers: **`-99` = unknown**, **`-88` = unknown but probably small (less than 10)**, and **`-77` = unknown but probably large (10 or more)**. Treating negative sentinels as valid counts biases participant and casualty models. All negative sentinel values are converted to `NaN` in cleaned columns while preserving uncleaned audit columns:

  * `npart`: **589** `-99` codes (`51.99%`) converted to `NaN` (preserved in `npart_raw`).

  * `ndeath`: **5** negative sentinel codes (`3` `-88` unknown small `<10` and `2` `-77` unknown large `>=10`, `0.44%`) converted to `NaN` (preserved in `ndeath_raw`).

  * `locnum` & `gislocnum`: **13** `-99` codes each (`1.15%`) converted to `NaN` (preserved in `locnum_raw` and `gislocnum_raw`).

* **Date & Duration Validation:** `startdate` and `enddate` are parsed into ISO-8601 (`YYYY-MM-DD`). Three events exhibit a discrepancy between reported `duration` and inclusive calendar duration (`duration_calculated`) and are explicitly flagged via `duration_mismatch_flag == True`: `5600990` (`2013-01-21` to `2013-01-24`: reported `1` vs. calculated `4`), `5601006` (`2013-08-20` to `2013-09-10`: reported `21` vs. calculated `22`), and `5601013` (`2013-11-09` to `2013-11-10`: reported `1` vs. calculated `2`).

* **1995 Duplicate-Narrative Pair Audit:** Event IDs **`5600387`** and **`5600388`** (both dated `1995-03-16`, `elocal = "Nationwide"`, `actor1 = "University students"`, `target1 = "Government"`, narrative: *"Students riot over school conditions, forcing the closure of campuses across the country."*) share identical attributes except event identifiers. Both records are retained with `duplicate_narrative_flag == True` and `duplicate_review_note` populated so downstream analysts can deduplicate explicitly without silent record deletion.

## Section 4: Explicit Data Limitations & Scientific Disclaimers

1. **Newswire Conflict Archive vs. Insurance & Campus Security Registers:** SCAD (`SCAD_South_Africa_Events.csv` and `SCAD_OPs_South_Africa.csv`, `1990–2017` / `1990–2016`) and ACLED (`acled_sa_protests_clean.csv`, `1997–2025`) are event-based conflict archives. Neither is a Sasria SOC Ltd insurance claims database, actuarial underwriting ledger, or official university protection-services incident log. Under-reporting of localised, non-newsworthy campus demonstrations is an inherent structural limitation.

2. **Heuristic Screening Flags vs. Ground-Truth Labels:** Both SCAD flags (`damage_wording_screen_flag`: `46` True; `education_candidate_flag`: `20` True) and ACLED flags (`acled_edu_screen_flag`: `3 144` True; `acled_higher_ed_screen_flag`: `2 022` True; `acled_damage_wording_screen_flag`: `4 896` True; `acled_edu_damage_screen_flag`: `583` True; `acled_higher_ed_damage_screen_flag`: `412` True) are deterministic lexical and metadata triage aids designed to prioritise manual review. A `False` value on any damage-wording flag indicates only that specific damage keywords were absent from the summary text—it **never** proves that zero property damage occurred.

3. **Exclusive Financial Scope & Non-Additivity Across Macro Benchmarks:** Verified institutional monetary losses exist **exclusively** in `dhet_and_reference_clean.csv` (**R345 781 504.97 ZAR** across `61` records). Macro-level estimates such as the Heher Commission Report (`R500M–R600M`) overlap partially with `SA_News_2016_Report` (`R300.30M`) and `DHET_2014_Parliamentary_Reply` (`R12.69M`) and must **never** be added to `dhet_and_reference_clean.csv` totals. Furthermore, because `dhet_and_reference_clean.csv` spans distinct reporting windows (`1994–2014`, `2005–2014`, `2015/16`, `2020/21`), records must be grouped by `timeframe_period` and `source_document` rather than treated as annual time-series panels.

4. **DHET 2021 Ministerial Statement Coverage & Omissions:** While the DHET 2021 Vandalisation Statement received submissions from `21` public universities regarding 2020/21 campus unrest (`3` awaiting reports), itemised monetary figures were published only for the **9** universities reporting quantified vandalisation repair costs (totaling **R32 791 397.39 ZAR**; the earlier 4-institution subset `UKZN`, `CPUT`, `UFH`, `UJ` sums to **R30 999 740.55** [`R31.00M`], while **CUT** ranks **3rd** at **R1 457 201.84**, bringing the true top 4 [`UKZN`, `CPUT`, `CUT`, `UFH`] to **R32 254 116.09**). Non-itemised or zero-reporting campuses were intentionally omitted rather than imputed as zero to preserve strict fidelity to official disclosures.

## Section 5: Ethical Guardrails & Constitutional Alignment

CampusShield SA is engineered in strict compliance with **Section 17 of the Constitution of the Republic of South Africa, 1996**, which guarantees that:

> *"Everyone has the right, peacefully and unarmed, to assemble, to demonstrate, to picket and to present petitions."*

To uphold constitutional rights, academic freedom, and responsible data science governance, all users and downstream models consuming these datasets must adhere to the following operational boundaries:

* **Permitted Decision-Support Uses:**

  * Early administrative readiness, facilities protection, and fire/safety preparedness at public universities and TVET colleges.

  * Proactive stakeholder mediation, Student Representative Council (SRC) engagement, and institutional grievance resolution prior to protest escalation.

  * Evidence-based capital budgeting, infrastructure resilience planning, and equitable DHET/institutional maintenance allocation.

* **Strictly Prohibited Uses:**

  * Individual student, staff, or activist profiling, biometric tracking, or social-media surveillance.

  * Predictive policing, preemptive disciplinary targeting, or suppression of peaceful student assembly.

  * Campus militarisation or deployment of disproportionate force against unarmed demonstrators.

* **Privacy & Aggregation Standard:** All SCAD, ACLED, and DHET datasets in this repository contain only organisation-level, institution-level, and public event records (`actor1–3`, `target1–2`, `institution_std`). No personally identifiable information (PII) of students or protesters is collected, inferred, or stored.
