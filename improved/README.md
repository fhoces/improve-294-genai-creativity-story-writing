# Table S3 of Doshi and Hauser (main creativity regressions) without Stata

What was improved and how it was checked: [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

This code runs, in R and Python, the part of the authors' Stata package that produces the regressions of the evaluators' novelty and usefulness ratings (Table S3 of arXiv v2, columns 1 to 8, among them the main 0.311 and 0.453). It starts from the authors' processed data or from their raw data.

## Files
- `code/main_from_processed.R`: translation of lines 59 to 76 and 140 to 168 of the authors' `03_analysis.do`. Reads either the authors' processed `.dta` files or the tables made by `prepare_from_raw.py`. Writes a tab-separated table.
- `code/prepare_from_raw.py`: translation of the parts of `01_writer_process_output.do` and `02_evaluator_process_output.do` that build the condition, the story id, the writer filters and the evaluator indices.
- `code/compare_tables.R`: compares the rebuilt tables with the authors' processed files, row by row. Writes `out/compare_tables.txt`.
- `code/check_against_paper.py`: compares the two results with the printed Table S3. Writes `out/checks.txt`.
- `test/run_tests.py`: tests on made-up files. They need nothing of the authors.
- `out/choices.tsv`: every choice the paper does not settle.

## Inputs (not in this repository)
The authors' package `GenAI_creativity_scripts.zip` (CC0): https://zenodo.org/records/11654403, a mirror of https://doi.org/10.5061/dryad.qfttdz0pm. Unzip it and put its inner folder at `inputs/pkg` (it holds `raw_data/`, `already_processed_data/` and `scripts/`). `inputs/SOURCES.tsv` lists the files with their sha256.

## Run
    Rscript code/main_from_processed.R inputs/pkg/already_processed_data out/s3_from_processed.tsv
    python3 code/prepare_from_raw.py inputs/pkg out/rebuilt
    Rscript code/main_from_processed.R out/rebuilt out/s3_from_raw.tsv
    Rscript code/compare_tables.R inputs/pkg/already_processed_data out/rebuilt out
    python3 code/check_against_paper.py
    python3 test/run_tests.py

Software used: R 4.4.0 (haven 2.5.4, sandwich 3.1.1), Python 3 with pandas 2.2.3 and numpy. No Stata, no paid service, no key.

The folder given to `main_from_processed.R` chooses the route. There is no other switch. `out/rebuilt/` holds rows of the authors' data and is not in this repository: the second command makes it.

## What is not rebuilt
The writers' DAT score (needs the GloVe vectors) and the story-similarity measures (need OpenAI embeddings, a paid key). The regressions above do not use them.
