
# Master's Degree in Bioinformatics & AI for Healthcare

Here I will store all the teaching materials for UIC's master's programme **Bioinformatics & AI in Health**. This github repository is going to be structured by its own Module and thematic block (ie: Module02_01 would be Module 2, thematic block 1)

## Module 02: Applied Bioinformatics & Agentic Workflows

Teaching materials for **Applied Bioinformatics & Agentic Workflows** in UIC's master's programme **Bioinformatics & AI in Health**. The course connects biological data work with practical command-line and programming skills. Students may use AI coding assistants to draft ideas and code, then check the results, assumptions, and failure behaviour themselves.

This is a growing course repository. Materials will be added as classes progress.

### Module map

| Module | Focus |
|---|---|
| [Module02_01](Module02_01/) | Thematic block 1: Unix terminal, biological text files, `grep`/`awk`/`sed`, and Bash script organization |
| [Module02_02](Module02_02/) | Thematic block 2: Python sequence analysis, bioinformatics file formats, validation, and release-readiness decisions |

### Find your way through Module02_01

| Start here | What it contains |
|---|---|
| [Session 1 guide](Module02_01/guides/S1_Unix_terminal_for_biologists.md) | Navigate files and inspect, filter, use editors (`awk`/`sed`) and combine biological text data. |
| [Session 2 guide](Module02_01/guides/S2_bash_scripting_and_organization.md) | Bash wrappers, configuration, symbolic links, and script review. |
| [Colab notebooks](Module02_01/notebooks/) | Both sessions as executable notebooks, with optional terminals and Google Drive inputs. |
| [Teaching data](Module02_01/data/teaching/) and [test fixtures](Module02_01/data/test/) | Small synthetic inputs and known-answer checks. The [data note](Module02_01/data/teaching/SOURCE.md) explains their provenance. |


Run the Session 1 and 2 guides from `Module02_01/guides`.

### Find your way through Module02_02


| Start here | What it contains |
|---|---|
| [Session 3 student notebook](Module02_02/notebooks/S03_python_basics_in_bioinformatics.ipynb) | Python basics, sequence analysis, and comparisons with Biopython. |
| [Session 4 student notebook](Module02_02/notebooks/S04_bioinformatics_formats_and_validation.ipynb) | Inspect and validate FASTA, FASTQ, SAM/BAM, VCF, GFF3/GTF, and BED conventions, including a real annotation/protein comparison. |
| [Session 5 student notebook](Module02_02/notebooks/S05_day_to_day_bioinformatician.ipynb) | Assess a blinded bacterial release candidate through intake, integrity, format, coordinate, and cross-file checks; record evidence and make a release decision. |
| [Homework assignment](Module02_02/homework/assignment.md) and [starter notebook](Module02_02/homework/H1_haemophilus_cds_to_protein.ipynb) | Extract strand-aware, multi-segment CDS from *H. influenzae*, translate with table 11, and compare at least six proteins with the supplied annotations. Submit the notebook, `protein_validation.tsv`, `README.md`, and `ai_use.md`. |
| [Teaching data](Module02_02/data/teaching/) | PhiX174 FASTA, a 100-read FASTQ excerpt, and matching orchid FASTA/GenBank records. See the [data notes](Module02_02/data/teaching/README.md). |
| [Haemophilus influenzae dataset](Module02_02/data/teaching/haemophilus_influenzae/) | Pinned Rd KW20 reference, GFF3 annotation, protein FASTA, teaching/homework subsets, known-answer tables, and checksums. See the [dataset notes](Module02_02/data/teaching/haemophilus_influenzae/README.md). |
| [Format-validation fixtures](Module02_02/data/test/) | Compact FASTA, FASTQ, SAM/BAM, VCF, GFF3, and BED examples containing known valid properties and deliberate defects. |
| [Session 5 blinded capstone data](Module02_02/data/capstone_blind/) | A complete bacterial release candidate containing a reference, paired reads, alignments, variants, annotation, target intervals, metadata, and integrity checks. |

#### Session 5 capstone release candidate

The blinded dataset is documented in its
[README](Module02_02/data/capstone_blind/README.md). It contains no patient or
participant information; the reads and variants are simulated for teaching.
Students must preserve the supplied inputs and support their release decision
with reproducible evidence.

| File | Role in the release candidate |
|---|---|
| [reference.fasta](Module02_02/data/capstone_blind/reference.fasta) | Blinded circular bacterial reference sequence. |
| [annotation.gff3](Module02_02/data/capstone_blind/annotation.gff3) | De-identified reference annotation using 1-based, closed coordinates. |
| [reads_R1.fastq.gz](Module02_02/data/capstone_blind/reads_R1.fastq.gz) and [reads_R2.fastq.gz](Module02_02/data/capstone_blind/reads_R2.fastq.gz) | Simulated paired-end sequencing reads. |
| [alignments.sam](Module02_02/data/capstone_blind/alignments.sam) | Text representation of the read alignments. |
| [alignments.bam](Module02_02/data/capstone_blind/alignments.bam) and [alignments.bam.bai](Module02_02/data/capstone_blind/alignments.bam.bai) | Coordinate-sorted binary alignments and their index. |
| [variants.vcf](Module02_02/data/capstone_blind/variants.vcf) | Candidate small variants for `sample_A`. |
| [targets.bed](Module02_02/data/capstone_blind/targets.bed) | Candidate target intervals using 0-based, half-open coordinates. |
| [manifest.json](Module02_02/data/capstone_blind/manifest.json) | Release expectations and simulation summary. |
| [checksums.sha256](Module02_02/data/capstone_blind/checksums.sha256) | SHA-256 values for delivery-integrity checks. |

## Software requirements

Complete the setup before working through `Module02_02`. The full installation,
verification commands, and before-class checklist are in
[Software requirements](Module02_02/SOFTWARE_REQUIREMENTS.md).

| Software | Use | Status |
|---|---|---|
| Python 3.10–3.12 | Run scripts and notebooks | Required |
| JupyterLab 4 | Work through the guided notebooks | Required |
| Biopython | Parse and analyse FASTA, FASTQ, and annotated sequence records | Required |
| NumPy, pandas, and Matplotlib | Numerical summaries, evidence tables, and biological figures | Required |
| `pysam` | Inspect SAM/BAM files from Python | Required |
| `gzip` and `sha256sum` | Validate compressed reads and file integrity | Required for the Session 5 workflow |
| `samtools` | Check BAM integrity, headers, and indexes | Strongly recommended |

Start Jupyter from the `Module02_02/` directory so that
the notebooks can resolve the supplied data paths consistently. Spark is not required.


## Bioinformatics file formats cheat sheet

Use this as a memory aid after inspecting the session examples. It does not
replace format documentation or format-aware validation.

| Format | Biological object | Critical convention | Preferred tool | Consequential cross-file check |
|---|---|---|---|---|
| FASTA | Named nucleotide or protein sequence | Sequence can wrap; identifiers must be stable | Biopython `SeqIO` | Identifier and sequence length |
| FASTQ | Read and per-base qualities | Sequence and quality lengths agree | Biopython `SeqIO` | Mate identifiers and counts |
| SAM/BAM | Read alignments | Flags, CIGAR, reference header, sorting | `pysam` or `samtools` | Reference names and lengths |
| VCF | Variants and optional genotypes | POS is 1-based; `REF` depends on the reference | Controlled parser or VCF-aware tool | `REF` versus FASTA |
| GFF3/GTF | Genome annotation | Nine fields; 1-based closed; attribute grammars differ | Controlled parser or annotation library | IDs, parents, bounds, protein identifiers |
| BED | Genomic intervals | 0-based half-open | Controlled parser or interval-aware tool | Bounds and overlaps |

## Module 04: Advanced Topics in AI for Healthcare

Teaching materials for thematic block 2, in UIC's master's programme **Bioinformatics & AI in Health**. The sessions connect clinical text inspection, scientific literature screening, and medical concept extraction with evaluation and source-based review. Students compare rules, learned biomedical models, and local language-model readings, then check their results against the original text.

This block is growing. Sessions 1–3 and the H04 assignment are available so far.

### Module map

| Module | Focus |
|---|---|
| [Module04_02](Module04_02/) | Thematic block 2: Parsing unstructured medical notes and extracting clinical data with language models, including Spanish- and Catalan-language clinical text. |

### Find your way through Module04_02

| Start here | What it contains |
|---|---|
| [Session 1 notebook](Module04_02/notebooks/S01_clinical_nlp_intro.ipynb) | Inspect clinical fragments, tokenize and segment sentences with spaCy, extract phrases, assign affirmed/negated/uncertain assertions, and evaluate exact spans. Includes a guided comparison of phrase coverage and assertion scope, error analysis, and reviewed exports. |
| [Session 2 notebook](Module04_02/notebooks/S02_scientific_text_mining.ipynb) | Compare a lexical screener with TF-IDF/logistic regression, evaluate validation predictions, inspect influential terms, and rank evidence sentences. Ask local Qwen for population, result, and limitation quotations, then verify their source offsets and applicability. |
| [Session 3 notebook](Module04_02/notebooks/S03_medical_report_concepts.ipynb) | Validate identifier replacements, extract multilingual concepts, compare a dictionary with a pretrained biomedical model, and inspect disease mappings. Refine assertion, temporality, and experiencer rules, evaluate their effects, and check Qwen's readings against source evidence. |
| [H04 assignment](Module04_02/assignment/home_assignment.md) and [starter notebook](Module04_02/assignment/H04_clinical_nlp.ipynb) | Investigate mortality or survival evidence in hospitalised adults with community-acquired pneumonia and assemble a subject-level cohort proposal for review. Submit an executed notebook, `AI_usage.md`, `literature_evidence.tsv`, `candidate_cohort.tsv`, and `ollama_runs.json` in one ZIP. |
| [Assignment data](Module04_02/assignment/data/) and [data dictionary](Module04_02/assignment/data/data_dictionary.md) | Fictional teaching corpus of 72 abstracts and 48 linked reports for 16 subjects, with fixed partitions, provisional labels, concept aliases, selected clinical annotations, and source checksums. |
| [AI-use template](Module04_02/assignment/AI_usage_template.md) | Document assistance used for the assignment and the independent checks performed. |
| [Session 1 clinical fragments](Module04_02/data/S01_clinical_fragments.jsonl) | 96 synthetic notes: 48 English, 24 Spanish, 12 Catalan, and 12 mixed-language records. |
| [Session 1 visible reference annotations](Module04_02/data/S01_gold_visible.jsonl) | Reference entity spans and assertions for evaluation. Only annotated records are scored; unannotated items are not negatives. |
| [Session 1 seed lexicon](Module04_02/data/S01_seed_lexicon.csv) | Language-specific phrases, entity labels, and canonical hints for the extraction baseline. |
| [Session 1 helpers](Module04_02/notebooks/utils/) | Supplied functions for input and offset validation, extraction, assertion checks, evaluation, review queues, and reproducible exports. |
| [Session 2 articles](Module04_02/data/S02_articles.jsonl) and [retrieval provenance](Module04_02/data/S02_article_provenance.csv) | Snapshot of 240 licensed English abstracts across four query families, with article-level source and licence metadata and the retrieval queries. |
| [Session 2 concept queries](Module04_02/data/S02_concept_queries.csv) | Multilingual aliases, English query terms, and ambiguity notes for the screening and passage-ranking exercises. |
| [Session 2 relevance labels](Module04_02/data/S02_relevance_gold_visible.csv) and [evidence annotations](Module04_02/data/S02_evidence_gold_visible.jsonl) | Provisional relevance labels for 48 training and 16 validation articles, plus 24 sentence anchors for optional exact-source agreement checks. The remaining 176 articles have no supplied relevance label. |
| [Session 3 medical reports](Module04_02/data/S03_medical_reports.jsonl) and [data dictionary](Module04_02/data/S03_data_dictionary.md) | 96 synthetic reports linked into 24 subject threads, each containing a progress note, laboratory interpretation, imaging fragment, and discharge summary. Includes English, Spanish, Catalan, and mixed-language text with invented identifiers. |
| [Session 3 concept dictionary](Module04_02/data/S03_concept_dictionary.csv) | Multilingual aliases, entity types, and teaching concept IDs. These IDs are local instructional vocabulary, not clinical terminology codes. |
| [Session 3 clinical annotations](Module04_02/data/S03_gold_visible.jsonl) and [identifier annotations](Module04_02/data/S03_deid_gold_visible.jsonl) | 180 clinical mentions and 72 identifier mentions across 24 reports, with original-text offsets and contextual attributes or replacement tokens. |
| [Session 3 generation manifest](Module04_02/data/S03_generation_manifest.json) | Dataset version, generation details, counts, distributions, and file hashes. |
| [Session 1 requirements](Module04_02/requirements-S01.txt) | Pinned dependencies for the local notebook environment. |
| [Sessions 2–3 requirements](Module04_02/requirements-S02-S03.txt) | Shared Python 3.10 CPU environment for scientific text mining, biomedical extraction, and the H04 assignment. |

Session 1 uses blank spaCy pipelines with tokenizers and sentence segmentation, plus phrase-matching rules. Sessions 2–3 add learned screening, biomedical extraction, and local Qwen comparisons. Throughout the block, students distinguish exact source alignment from correct scientific or clinical interpretation.

### Software requirements for Module04_02

For Session 1, install its dependencies in your course Python environment. From the repository root:

```bash
python -m pip install -r Module04_02/requirements-S01.txt
jupyter lab Module04_02/notebooks/S01_clinical_nlp_intro.ipynb
```

For Sessions 2–3 and H04, use the separate shared **Python 3.10** environment and its requirements file. With that environment active, run from the repository root:

```bash
python -m pip install -r Module04_02/requirements-S02-S03.txt
jupyter lab Module04_02/notebooks/S02_scientific_text_mining.ipynb
```

Use the same environment for the Session 3 and assignment notebooks. Prepare the biomedical model and any disease-linking weights before class: Session 3 supports HunFlair2 or the SciSpaCy BC5CDR alternative supplied by the shared requirements. The BC5CDR demonstration in Session 2 is optional. For H04, open the notebook from `Module04_02/assignment/` or set its `ROOT` to that folder.

The local language-model exercises use Ollama with `qwen3:1.7b` or the lighter `qwen3:0.6b`, running before the inference cells. Follow each notebook's Google Drive and data-path settings for Colab. A hosted Colab runtime cannot reach your laptop's Ollama through its own loopback address; use a local runtime or run inference locally and import your saved requests and raw responses as described in the notebooks.

The Session 1 and Session 3 clinical texts and all H04 corpora are synthetic; Session 2 uses published abstracts with source and licence metadata. Keep the supplied inputs unchanged and retain original-text offsets when checking extracted evidence.

For Session 1, complete the review steps before enabling exports. Reviewed runs are saved in new directories under `Module04_02/outputs/S01_runs/<run-name>/`, with extraction results, review information, and version/input-hash evidence. Running Session 1 with its default settings writes no outputs.
