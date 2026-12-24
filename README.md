# Improvement of "Generative AI Enhances Individual Creativity but Reduces the Collective Diversity of Novel Content" (Doshi and Hauser)

arXiv 2312.00506, version 2, January 2024 (also Science Advances, 2024).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: R and Python code, translated from
the authors' Stata files by the census project, for the main regressions (Table S3), from the raw data of the experiment to the printed
table. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://arxiv.org/abs/2312.00506v2. The journal article: https://doi.org/10.1126/sciadv.adn5290.
- **The authors' code and data** (public, CC0): https://doi.org/10.5061/dryad.qfttdz0pm, mirrored at https://zenodo.org/records/11654403.
  The file used here is `GenAI_creativity_scripts.zip` of the Zenodo record. `improved/inputs/SOURCES.tsv` lists the sha256 of each file.

## Running

R with haven and sandwich, Python 3 with pandas and numpy. Unzip the authors' package and put its inner folder at `improved/inputs/pkg`. From
`improved/`:

    Rscript code/main_from_processed.R inputs/pkg/already_processed_data out/s3_from_processed.tsv   # from the processed data
    python3 code/prepare_from_raw.py inputs/pkg out/rebuilt                                          # the tables from the raw data
    Rscript code/main_from_processed.R out/rebuilt out/s3_from_raw.tsv                               # from the raw data
    Rscript code/compare_tables.R inputs/pkg/already_processed_data out/rebuilt out                  # rebuilt against processed
    python3 code/check_against_paper.py                                                              # results against the printed table
    python3 test/run_tests.py                                                                        # made-up files, no data needed
