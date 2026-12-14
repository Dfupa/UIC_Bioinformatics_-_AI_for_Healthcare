# Session 3 medical-report data dictionary

## Package purpose

This medium-sized, wholly synthetic package supports concept extraction,
context attributes, de-identification, exact-span evaluation, and qualitative
error analysis. The 96 reports form 24 longitudinal teaching threads: every
synthetic subject has one progress note, laboratory interpretation, imaging
fragment, and discharge summary.

## `S03_medical_reports.jsonl`

One JSON object per line and one line per report.

| Field | Type | Meaning |
|---|---|---|
| `report_id` | string | Unique sortable teaching identifier. |
| `subject_key` | string | Synthetic linkage key shared by the four reports in a thread; not a clinical identifier. |
| `report_type` | string | `progress_note`, `lab_interpretation`, `imaging_fragment`, or `discharge_summary`. |
| `language` | string | `en`, `es`, `ca`, or intentionally code-switched `mixed`. |
| `text` | string | UTF-8 clinical-style report containing deliberately synthetic identifiers. |
| `encounter_date` | ISO date string | Synthetic encounter date used for temporal exercises. |
| `synthetic` | boolean | Always `true`. |
| `content_version` | string | Dataset content version; currently `1.0`. |
| `difficulty_tags` | array of strings | Declared phenomena present in the teaching record. |
| `source_template_id` | string | Traceable generation-template family, not a source-record identifier. |

The source reports include synthetic direct identifiers on purpose so that
students can detect and replace them. They must never be substituted with real
patient data.

## `S03_gold_visible.jsonl`

Student-visible clinical annotations for 24 reports. There is one JSON object
per mention, not one object per report.

| Field | Type | Meaning |
|---|---|---|
| `annotation_id` | string | Unique mention identifier. |
| `report_id` | string | Foreign key into `S03_medical_reports.jsonl`. |
| `start_char`, `end_char` | integer | Zero-based, half-open Unicode character offsets into `text`. |
| `surface` | string | Exact text slice at the offsets. |
| `entity_type` | string | `SYMPTOM`, `TEST`, `LAB_FINDING`, `DIAGNOSIS`, or `TREATMENT`. |
| `normalized_concept_id` | string | Foreign key into the concept dictionary. |
| `assertion` | string | `affirmed`, `negated`, `uncertain`, or `hypothetical`. |
| `temporality` | string | `historical`, `current`, `future`, or `unspecified`. |
| `experiencer` | string | `patient`, `family`, `other`, or `unclear`. |
| `review_status` | string | `automatic_candidate` or `human_review`. |

The visible subset contains 12 English, 6 Spanish, 3 Catalan, and 3 mixed
reports. It also contains six reports of each report type. It is intended for
development and transparent evaluation, not as an instructor holdout.

## `S03_deid_gold_visible.jsonl`

Student-visible identifier annotations for the same 24 reports.

| Field | Type | Meaning |
|---|---|---|
| `annotation_id` | string | Unique identifier-mention ID. |
| `report_id` | string | Foreign key into the report file. |
| `start_char`, `end_char` | integer | Zero-based, half-open Unicode character offsets. |
| `surface` | string | Exact synthetic identifier in the source text. |
| `identifier_type` | string | `PATIENT_NAME`, `CLINICIAN_NAME`, `MRN`, `PHONE`, `EMAIL`, `ADDRESS`, or `FACILITY`. |
| `replacement` | string | Deterministic teaching replacement such as `[MRN_004]`. |
| `review_status` | string | `automatic_candidate` or `human_review`. |

## `S03_concept_dictionary.csv`

| Column | Meaning |
|---|---|
| `concept_id` | Teaching concept identifier used by visible annotations. |
| `entity_type` | Target clinical entity class. |
| `canonical_label` | Language-independent instructional label, generally English. |
| `language` | Language group of the alias. |
| `alias` | Surface form used by the generated reports. |
| `review_status` | Editorial status: English candidate review or pending fluent review. |

The dictionary is an instructional normalization table, not SNOMED CT, ICD,
LOINC, RxNorm, or another clinical terminology. Do not infer interoperability
or clinical equivalence from its IDs.

## `S03_generation_manifest.json`

Records the generator filename and hash, content version, report and annotation
counts, language and report-type distributions, visible report IDs, and SHA-256
hashes for the four generated machine-readable data files.

## Relational overview

```text
subject_key
  └── four medical reports
        ├── visible clinical mentions ── normalized_concept_id ── concept dictionary
        └── visible identifier mentions ── deterministic replacement token
```

## Expected counts for version 1.0

- 96 reports and 24 subject threads
- 24 reports per report type
- 48 English, 24 Spanish, 12 Catalan, and 12 mixed reports
- 24 visible-gold reports at 12/6/3/3 by language
- 6 visible-gold reports per report type
- 180 visible clinical annotations
- 72 visible identifier annotations

Counts are version checks, not evidence that the text is linguistically or
clinically valid. Human review remains necessary.
