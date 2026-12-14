# Sources and reference scope

All articles and reports are fictional teaching documents with internal identifiers. Each article describes a separate simulated study.

| File | Unit and use |
|---|---|
| articles.jsonl | 72 original titles and abstracts. Fixed partitions contain 32 training, 16 validation and 24 application records. |
| article_labels.tsv | Binary question-specific relevance for training and validation. Join by article_id and check partition. |
| subjects.jsonl | 16 subjects with age in years, inpatient status, one indexed encounter and a subject-level partition. |
| clinical_reports.jsonl | 48 linked progress, investigation and discharge reports. Join on subject_id and encounter_id; use report_order for sequence. Original text includes fictional chart identifiers. English, Spanish and Catalan reports are represented. |
| concept_dictionary.tsv | Multilingual phrase aliases, course concept IDs, entity types and course labels. These identifiers represent local vocabulary. |
| visible_clinical_annotations.tsv | 35 selected development mentions from five subjects. Coordinates are zero-based, half-open in original Unicode text. Assertion is affirmed, negated, uncertain or hypothetical; time is current, historical or future; experiencer is patient or family. |
| source_manifest.tsv | SHA-256 hashes of the other distributed data files. |
