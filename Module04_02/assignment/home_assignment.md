# From scientific evidence to clinical cohorts


Clara and her collaborators at Hospital Universitario del Sol are considering a retrospective study of mortality in adults admitted with community-acquired pneumonia (CAP). Before they request access to hospital records, they need to know what outcomes comparable studies actually measured. A paper about pneumonia may report time on oxygen and mention mortality only in its introduction. Even in an eligible paper, the population definition and the result may appear several sentences apart.

The hospital faces a different problem. A search for pneumonia finds differential diagnoses, family histories and infections acquired on the ward. A tagger can mark the right words and a terminology linker can still assign the wrong acquisition setting. Nor does an encounter necessarily tell one consistent story. An admission impression may be revised after imaging, copied into a discharge letter or contradicted without explanation.

Prepare a feasibility assessment for Clara. Ask **which abstracts report observed mortality or survival outcomes in hospitalised adult humans with community-acquired pneumonia**, and **which subjects have sufficient documentation to warrant cohort review**. The materials are fictional. They support a bounded investigation of these methods, with no basis for estimating actual mortality, diagnosing patients, claiming a systematic literature review or endorsing deployment.

## Investigation

Use the [notebook](H04_clinical_nlp.ipynb) as your working document. Add cells, functions and figures where your analysis requires them. The original source text must remain recoverable. The [data dictionary](data/data_dictionary.md) describes the joins and the scope of the provisional reference.

| Work | Evidence Clara needs |
|---|---|
| Explore the collection | Establish the units and relationships, compare lengths, languages and partition composition, and identify a limitation. |
| Screen abstracts | Compare the supplied rule and your TF-IDF/logistic regression model. Justify features and cutoff. Fit vocabulary, IDF and classifier on training text only. Keep IDs, order and reference labels out of the features. Report validation TP, FP, TN, FN, precision, recall and F1, interpret influential terms and inspect errors against source text. Preserve the original results if validation informs another run. |
| Find evidence | Select about three application records from your results, including disagreement where available and a challenging or deprioritised case. Rank passages, check exact source slices and document population, admission, acquisition, observed outcome and time horizon. Explain a misleading or incomplete retrieval. |
| Extract clinical information | Challenge an identifier or source-coordinate check. Explain residual privacy risk and the effect of replacement on offsets. Run your dictionary extractor over the reports and a learned model on two or three English reports. Compare boundaries, coverage and categories. Inspect several disease mappings using HunFlair2, or use BC5CDR and explicitly compare against course dictionary identities. Reconcile what you found in your mention table. Refine a context rule and test both a target improvement and a potential regression. |
| Assemble the cohort | Produce an automatic proposal for every subject from the extracted evidence and metadata. Inspect a small selection of original threads, including conflicts. Preserve the initial proposal alongside corrections and untouched provisional decisions. Test duplicates, missing evidence or conflicting reports. |
| Cross-check with Ollama | Select four cases across both corpora from your results, including ordinary and difficult readings. Record your own interpretation first. Run local Qwen with your prompts. Preserve each initial response and repeat one case with one purposeful prompt change. Compare labels, target, exact evidence, governing words and abstention with your own reading and previous methods. |
| Advise Clara | Give a concise judgement citing article, subject and report IDs and passages. Explain the effect of representation, model-only findings and source review on your conclusions. Identify what would need independent evaluation before a real study. |

Use four figures to support your account: corpus exploration, comparative screening performance, extraction or contextual agreement, and subject routes before and after review. Label axes and denominators, identify series and interpret each figure. Keep the four LLM cases visible individually.

### Cohort ascertainment

The unit of inclusion is the subject’s indexed encounter. **CANDIDATE** requires an admitted adult and current, affirmed CAP attributed to the patient with source support. **EXCLUDE** requires positive grounds that an inclusion criterion fails. Use **REVIEW** for insufficient evidence, unresolved terminology or conflicting accounts. A failed match leaves a gap. Repeating a finding across reports does not create another subject. Explain your rule for handling changes in certainty and identify the wording that justifies any override.

Judge entity recognition, terminology identity and contextual interpretation separately. The selected reference mentions permit attribute agreement among compatible matched spans. State that denominator and how many annotated targets were missed. The reference does not support full-corpus NER precision or recall. Prompting a local model yields another interpretation to check against the source. It supplies neither an independent clinical reference nor a statistical validation set.

## Submission and marking

Submit one ZIP with **H04_<student_name>.ipynb**, **AI_usage.md**, **literature_evidence.tsv**, **candidate_cohort.tsv** and **ollama_runs.json**. Keep intermediate tables, figures, tests and conclusion in the executed notebook. Each evidence row needs its article ID, passage and original offsets, eligibility decision, endpoint and justification. Each cohort row needs subject ID, automatic and final routes, review status, supporting report IDs, source evidence and decision rationale. Preserve the requests, settings, model identifier and available digest/version, execution environment, raw responses and revision relationship in JSON. Show how to reproduce your analysis from the original inputs.

| Criterion | Points |
|---|---:|
| Screening and evaluation | 20 |
| Evidence extraction | 15 |
| Privacy and source integrity | 10 |
| NER, linking and context | 20 |
| Candidate cohort | 15 |
| Ollama inference and verification | 10 |
| Figures and interpretation | 5 |
| Reproducibility and AI documentation | 5 |

Alternative implementations and justified review decisions can receive full credit. Model errors are evidence to analyse. Development assistants are permitted. Describe observable assistance and your independent checks in the [AI-use template](AI_usage_template.md). Keep real clinical data and credentials out of every prompt.
