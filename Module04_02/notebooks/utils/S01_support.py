"""Prepared Session 1 helper functions.

Inputs are unchanged synthetic records, visible gold and seed lexicon.

Note that a blank spaCy pipeline is not a trained clinical entity recognizer.
The limited assertion baseline deliberately retains cross-sentence leakage for the exercise purposes,
but feel free to improve and iterate over it.
"""

import hashlib
import json
from pathlib import Path

import pandas as pd
import spacy
from spacy.matcher import PhraseMatcher
from module04_support import require_files, runtime_versions

LANGUAGES = ("en", "es", "ca", "mixed")
KEY_COLUMNS = ["record_id", "start_char", "end_char", "label"]
PREDICTION_COLUMNS = (
    KEY_COLUMNS[:1] + ["language"] + KEY_COLUMNS[1:3] + ["entity", "label"]
)


def load_inputs(project_root):
    """Return (records, gold, seed) tables.
    """
    paths = require_files(
        project_root,
        [
            "Module04_02/data/S01_clinical_fragments.jsonl",
            "Module04_02/data/S01_gold_visible.jsonl",
            "Module04_02/data/S01_seed_lexicon.csv",
        ],
    )
    records = pd.read_json(
        paths[0],
        lines=True,
        dtype={
            "record_id": "string",
            "language": "string",
            "note_type": "string",
            "text": "string",
            "content_version": "string",
        },
    )
    gold = pd.read_json(
        paths[1], lines=True, dtype={"record_id": "string", "entity_id": "string"}
    )
    seed = pd.read_csv(paths[2])
    validate_inputs(records, gold, seed)
    return records, gold, seed


def validate_inputs(records, gold, seed):
    """Raise on shape/identity/version/slice failure; return None when valid."""
    required = {
        "record_id",
        "language",
        "note_type",
        "text",
        "difficulty_tags",
        "synthetic",
        "content_version",
    }
    missing = required - set(records.columns)
    if missing:
        raise ValueError(f"Record fields are missing: {sorted(missing)}")
    if records["record_id"].isna().any() or records["record_id"].duplicated().any():
        raise ValueError("Record identifiers must be present and unique.")
    for text in records["text"]:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Every record must contain non-empty text.")
    for tags in records["difficulty_tags"]:
        if not isinstance(tags, list) or not all(isinstance(tag, str) for tag in tags):
            raise ValueError("difficulty_tags must contain lists of strings.")
    if records["language"].value_counts().to_dict() != {
        "en": 48,
        "es": 24,
        "ca": 12,
        "mixed": 12,
    }:
        raise ValueError(
            "Expected language counts: 48 English, 24 Spanish, 12 Catalan, 12 mixed."
        )
    if not records["synthetic"].eq(True).all():
        raise ValueError("Every Session 1 record must be explicitly synthetic.")
    if set(records["content_version"]) != {"1.1"}:
        raise ValueError("Session 1 expects content_version 1.1.")
    if not set(KEY_COLUMNS + ["entity", "assertion"]).issubset(gold.columns):
        raise ValueError("Gold annotations are missing required fields.")
    if not set(gold["record_id"]).issubset(set(records["record_id"])):
        raise ValueError("Gold annotations refer to unknown records.")
    if not {"language", "pattern", "label", "canonical_hint"}.issubset(seed.columns):
        raise ValueError("Seed lexicon is missing required fields.")
    validate_offsets(gold, records)


def make_pipelines():
    """Return en/es/ca blank tokenizer + sentencizer objects
    Note that we are not using a trained NER."""
    pipelines = {}
    for language in ("en", "es", "ca"):
        pipeline = spacy.blank(language)
        pipeline.add_pipe("sentencizer")
        pipelines[language] = pipeline
    return pipelines


def pipeline_for_language(pipelines, language):
    """Handler function for clinical notes"""
    if language == "mixed":
        return pipelines["es"]
    return pipelines[language]


def token_table(record, pipelines):
    """Return token/source-offset/punctuation rows for one record"""
    doc = pipeline_for_language(pipelines, record["language"])(record["text"])
    rows = []
    for token in doc:
        rows.append(
            {
                "token": token.text,
                "start_char": token.idx,
                "end_char": token.idx + len(token.text),
                "is_punct": token.is_punct,
            }
        )
    return pd.DataFrame(rows)


def sentence_table(record, pipelines):
    """Return sentence rows with original half-open offsets"""
    doc = pipeline_for_language(pipelines, record["language"])(record["text"])
    rows = []
    for sentence in doc.sents:
        rows.append(
            {
                "sentence": sentence.text,
                "start_char": sentence.start_char,
                "end_char": sentence.end_char,
            }
        )
    return pd.DataFrame(rows)


def extract_entities(records, seed_lexicon, pipelines, additional_patterns=()):
    """Return six-column entity table, in original record and span order.

    Additional rows are in-memory settings, never writes to the source lexicon.
    We are mathcing case-insensitively, keeping overlaps, and combine es/ca/mixed 
    phrases for mixed notes. 
    Canonical_hint is descriptive for this exercise. 
    """
    additions = list(additional_patterns)
    for row in additions:
        if set(row) != {"language", "pattern", "label", "canonical_hint"}:
            raise ValueError(
                "Pattern row requires language, pattern, label, canonical_hint only."
            )
        if row["language"] not in LANGUAGES or row["label"] not in set(
            seed_lexicon["label"]
        ):
            raise ValueError("Use an existing language and entity label.")
        if not isinstance(row["pattern"], str) or not row["pattern"].strip():
            raise ValueError("Pattern text must be non-empty.")
    working_lexicon = seed_lexicon.copy()
    if additions:
        working_lexicon = pd.concat(
            [working_lexicon, pd.DataFrame(additions)], ignore_index=True
        )

    def pipeline_for_language(language):
        if language == "mixed":
            return pipelines["es"]
        return pipelines[language]

    def build_matcher(language, lexicon):
        nlp = pipeline_for_language(language)
        matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
        accepted_languages = {language}
        if language == "mixed":
            accepted_languages = {"es", "ca", "mixed"}
        subset = lexicon.loc[lexicon["language"].isin(accepted_languages)]
        for label, rows in subset.groupby("label"):
            patterns = [nlp.make_doc(pattern) for pattern in rows["pattern"]]
            matcher.add(label, patterns)
        return matcher

    matchers = {
        language: build_matcher(language, working_lexicon)
        for language in ("en", "es", "ca", "mixed")
    }

    def extract_record(record):
        nlp = pipeline_for_language(record["language"])
        doc = nlp(record["text"])
        extracted = []
        for match_id, start_token, end_token in matchers[record["language"]](doc):
            span = doc[start_token:end_token]
            extracted.append(
                {
                    "record_id": record["record_id"],
                    "language": record["language"],
                    "start_char": span.start_char,
                    "end_char": span.end_char,
                    "entity": span.text,
                    "label": nlp.vocab.strings[match_id],
                }
            )
        return sorted(
            extracted, key=lambda item: (item["start_char"], item["end_char"])
        )

    prediction_rows = [
        entity for _, record in records.iterrows() for entity in extract_record(record)
    ]
    prediction_columns = [
        "record_id",
        "language",
        "start_char",
        "end_char",
        "entity",
        "label",
    ]
    predictions = pd.DataFrame(prediction_rows, columns=prediction_columns)
    validate_offsets(predictions, records)
    return predictions


NEGATION_CUES = (
    "no ",
    "not ",
    "denies ",
    "denied ",
    "niega ",
    "nega ",
    "sense ",
    "sin ",
)
UNCERTAINTY_CUES = (
    "possible ",
    "possibly ",
    "suspected ",
    "may ",
    "podría ",
    "possible ",
    "sospita ",
)


def classify_assertion(text: str, start_char: int, end_char: int) -> str:
    """Basic classification"""
    del end_char  # Included in the interface for improved implementations.
    left_context = text[max(0, start_char - 50) : start_char].casefold()
    if any(cue in left_context for cue in UNCERTAINTY_CUES):
        return "uncertain"
    if any(cue in left_context for cue in NEGATION_CUES):
        return "negated"
    return "affirmed"


def attach_assertions(predictions, records, classifier=classify_assertion):
    """Return a copy with assertion values"""
    result = predictions.copy()
    record_text = records.set_index("record_id")["text"].to_dict()
    labels = []
    for row in result.itertuples(index=False):
        label = classifier(record_text[row.record_id], row.start_char, row.end_char)
        if label not in {"affirmed", "negated", "uncertain"}:
            raise ValueError("Assertion outside the three-label contract.")
        labels.append(label)
    result["assertion"] = labels
    return result


def validate_offsets(predictions, records):
    """Check record IDs and original-source slices; does not prove label meaning."""
    sources = records.set_index("record_id")["text"].to_dict()
    for row in predictions.itertuples(index=False):
        if row.record_id not in sources:
            raise ValueError(f"Unknown record ID: {row.record_id}")
        text = sources[row.record_id]
        start, end = row.start_char, row.end_char
        if isinstance(start, bool) or isinstance(end, bool):
            raise ValueError("Boolean values are not offsets.")
        if int(start) != start or int(end) != end or not 0 <= start < end <= len(text):
            raise ValueError(f"Invalid offsets: {row.record_id}")
        if text[int(start) : int(end)] != row.entity:
            raise ValueError(f"Offset mismatch: {row.record_id}")
    return True


def assertion_tests(classifier=classify_assertion, cases=None):
    """Return authored rows and not additional corpus data.
    """
    if cases is None:
        cases = [
            ("No fever today.", "fever", "negated"),
            ("Possible pneumonia.", "pneumonia", "uncertain"),
            ("The patient has fever.", "fever", "affirmed"),
            ("Niega cefalea.", "cefalea", "negated"),
            ("Es considera un possible hipotiroïdisme.", "hipotiroïdisme", "uncertain"),
            # Deliberate scope trap: the earlier negation should not apply to cough.
            ("No fever yesterday. Today the patient has cough.", "cough", "affirmed"),
        ]

    rows = []
    for text, entity, expected in cases:
        start = text.index(entity)
        observed = classifier(text, start, start + len(entity))
        rows.append(
            {
                "text": text,
                "entity": entity,
                "expected": expected,
                "observed": observed,
                "passed": observed == expected,
            }
        )
    return pd.DataFrame(rows)


def exact_metrics(predicted, expected):
    """Function to compute precsion, recall and f1 score for predicted and expected dataframes
    """
    predicted_keys = set(predicted[KEY_COLUMNS].itertuples(index=False, name=None))
    expected_keys = set(expected[KEY_COLUMNS].itertuples(index=False, name=None))
    true_positive = len(predicted_keys & expected_keys)
    precision = true_positive / len(predicted_keys) if predicted_keys else 0.0
    recall = true_positive / len(expected_keys) if expected_keys else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}


def parse_assertion_proposal(response_text, schema_path):
    """Optional route: parse JSON and validate the existing formal schema."""
    try:
        from jsonschema import Draft202012Validator
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "Optional formal proposal checking needs jsonschema; ask the instructor."
        ) from exc
    schema = json.loads(Path(schema_path).read_text(encoding="utf-8"))
    pending = [schema]
    while pending:
        item = pending.pop()
        if isinstance(item, dict):
            if "$ref" in item and not item["$ref"].startswith("#"):
                raise ValueError("Only local schema references are permitted.")
            pending.extend(item.values())
        elif isinstance(item, list):
            pending.extend(item)
    Draft202012Validator.check_schema(schema)
    proposal = json.loads(response_text)
    Draft202012Validator(schema).validate(proposal)
    return proposal


def evaluate(predictions, gold, records):
    """Return metrics, counts, by-language rows, FP/FN and aligned assertion rows.

    Evaluate only records in visible gold, not unannotated corpus items.
    """
    evaluated = predictions.loc[
        predictions["record_id"].isin(set(gold["record_id"]))
    ].copy()
    gold_keys = set(gold[KEY_COLUMNS].itertuples(index=False, name=None))
    predicted_keys = set(evaluated[KEY_COLUMNS].itertuples(index=False, name=None))
    false_negatives = gold.loc[
        gold[KEY_COLUMNS].apply(tuple, axis=1).isin(gold_keys - predicted_keys)
    ].copy()
    false_positives = evaluated.loc[
        evaluated[KEY_COLUMNS].apply(tuple, axis=1).isin(predicted_keys - gold_keys)
    ].copy()
    languages = []
    for language in LANGUAGES:
        ids = set(records.loc[records["language"].eq(language), "record_id"])
        scores = exact_metrics(
            evaluated.loc[evaluated["record_id"].isin(ids)],
            gold.loc[gold["record_id"].isin(ids)],
        )
        languages.append({"language": language, **scores})
    aligned = evaluated.merge(
        gold[KEY_COLUMNS + ["assertion"]],
        on=KEY_COLUMNS,
        how="inner",
        suffixes=("_predicted", "_gold"),
    )
    assertion_accuracy = None
    if len(aligned):
        assertion_accuracy = float(
            aligned["assertion_predicted"].eq(aligned["assertion_gold"]).mean()
        )
    return {
        "overall": exact_metrics(evaluated, gold),
        "by_language": pd.DataFrame(languages),
        "counts": {
            "TP": len(gold_keys & predicted_keys),
            "FP": len(predicted_keys - gold_keys),
            "FN": len(gold_keys - predicted_keys),
            "reference_entities": len(gold_keys),
            "evaluated_predictions": len(predicted_keys),
            "partition": "visible gold records",
        },
        "false_negatives": false_negatives,
        "false_positives": false_positives,
        "aligned_assertions": aligned,
        "assertion_accuracy": assertion_accuracy,
    }


def review_queue(records, instructor=False):
    """Return record/language/decision/reason table"""
    tags = {"code_switching", "family_history", "misspelling", "uncertainty"}
    if instructor:
        tags.update({"conditional", "span_boundary"})
    rows = []
    for _, record in records.iterrows():
        reasons = sorted(set(record["difficulty_tags"]) & tags)
        if reasons:
            decision, rationale = "human_review", ";".join(reasons)
        elif instructor:
            decision = "provisional_automatic_use"
            rationale = "no predefined high-risk tag; retain ordinary quality review"
        else:
            continue
        rows.append(
            {
                "record_id": record["record_id"],
                "language": record["language"],
                "decision": decision,
                "reason": rationale,
            }
        )
    return pd.DataFrame(rows, columns=["record_id", "language", "decision", "reason"])


def stage_fingerprint(records, seed, patterns, pipelines):
    """Hash current inputs/settings/helper/runtime/pipeline bytes."""
    digest = hashlib.sha256()
    for table in (records, seed):
        digest.update(table.to_json(orient="records", force_ascii=False).encode())
    digest.update(
        json.dumps(list(patterns), sort_keys=True, ensure_ascii=False).encode()
    )
    digest.update(Path(__file__).read_bytes())
    digest.update(Path(__file__).with_name("module04_support.py").read_bytes())
    digest.update(json.dumps(runtime_versions(), sort_keys=True).encode())
    for language in ("en", "es", "ca"):
        digest.update(pipelines[language].to_bytes())
    return digest.hexdigest()


def require_current(signature, records, seed, patterns, pipelines):
    """Block stale processing. Rerun extraction onward and renew human decisions."""
    if signature != stage_fingerprint(records, seed, patterns, pipelines):
        raise ValueError(
            "Stale checkpoint: rerun the extraction stage and all downstream stages."
        )
    return True


def verify_pattern_change(before, after, records, pattern):
    """Intended match + unchanged other languages for the one English pattern edit."""
    validate_offsets(after, records)
    matches = after.loc[
        after["language"].eq(pattern["language"])
        & after["entity"].str.casefold().eq(pattern["pattern"].casefold())
    ]
    before_other = before.loc[~before["language"].eq(pattern["language"])].reset_index(
        drop=True
    )
    after_other = after.loc[~after["language"].eq(pattern["language"])].reset_index(
        drop=True
    )
    before_keys = set(before[KEY_COLUMNS].itertuples(index=False, name=None))
    intended_keys = set(matches[KEY_COLUMNS].itertuples(index=False, name=None))
    return {
        "intended_phrase_found": bool(len(matches)),
        "new_match_added": bool(intended_keys - before_keys),
        "other_languages_unchanged": before_other.equals(after_other),
        "source_offsets_valid": True,
    }


def export_run(
    project_root,
    run_name,
    predictions,
    queue,
    records,
    seed,
    patterns,
    pipelines,
    signature,
    evidence,
    human_reviewed=False,
    audience="student",
):
    """Explicit exclusive export of three original filenames + reproducibility manifest.
    """
    require_current(signature, records, seed, patterns, pipelines)
    validate_offsets(predictions, records)
    if len(patterns) != 1 or patterns[0]["language"] != "en":
        raise ValueError(
            "Complete the one English pattern modification before final handoff."
        )
    expected = attach_assertions(
        extract_entities(records, seed, pipelines, patterns), records
    )
    baseline = attach_assertions(extract_entities(records, seed, pipelines), records)
    if not predictions.equals(expected) or not queue.equals(review_queue(records)):
        raise ValueError(
            "Output tables changed after processing; rerun the supplied candidate stage."
        )
    if not all(
        verify_pattern_change(baseline, expected, records, patterns[0]).values()
    ):
        raise ValueError(
            "The selected pattern needs a verified new match; inspect or reset it."
        )
    if not human_reviewed:
        raise ValueError(
            "Human review is still pending; do not export a verified handoff."
        )
    for field in ("record_id", "observed", "consequence", "decision", "ai_mode"):
        if not isinstance(evidence.get(field), str) or not evidence[field].strip():
            raise ValueError(f"Complete your own evidence field: {field}")
    if evidence["record_id"] not in set(records["record_id"]):
        raise ValueError("Error explanation must reference an existing record.")
    if evidence["decision"] not in {"revise", "human_review", "withhold"}:
        raise ValueError(
            "Choose revise, human_review or withhold; not clinical authorization."
        )
    if evidence["ai_mode"] not in {"none", "supplied example", "live assistant"}:
        raise ValueError("Declare actual AI use.")
    if evidence["ai_mode"] != "none" and not evidence.get("ai_note", "").strip():
        raise ValueError(
            "Record the real prompt/suggestion, decision and test evidence."
        )
    if not run_name or Path(run_name).name != run_name or run_name in {".", ".."}:
        raise ValueError("Use a single new directory name, not a path.")
    if audience not in {"student", "instructor"}:
        raise ValueError("Unknown audience.")
    root = Path(project_root).resolve()
    parent = (
        root / "Module04_02" / ("outputs" if audience == "student" else "solutions")
    )
    base = parent / "S01_runs"
    if parent.resolve() != parent or base.resolve() != base:
        raise ValueError("Output directories must not redirect through symbolic links.")
    destination = base / run_name
    destination.mkdir(parents=True, exist_ok=False)
    predictions.to_json(
        destination / "S01_extraction_results.jsonl",
        orient="records",
        lines=True,
        force_ascii=False,
    )
    queue.to_csv(destination / "S01_review_queue.csv", index=False)
    log = "# Session 1 actual AI-use and verification record\n\n"
    for field, value in evidence.items():
        log += f"## {field}\n\n{value}\n\n"
    (destination / "S01_ai_use_log.md").write_text(log, encoding="utf-8")
    manifest = {
        "stage_fingerprint": signature,
        "versions": runtime_versions(),
        "patterns": list(patterns),
        "audience": audience,
        "input_sha256": {},
        "status": "human-reviewed teaching run, not clinical approval",
    }
    for filename in (
        "S01_clinical_fragments.jsonl",
        "S01_gold_visible.jsonl",
        "S01_seed_lexicon.csv",
    ):
        path = root / "Module04_02" / "data" / filename
        manifest["input_sha256"][filename] = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()
    (destination / "S01_run_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return destination
