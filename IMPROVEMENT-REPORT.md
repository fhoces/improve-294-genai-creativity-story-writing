# Improvement report: the main creativity regressions of "Generative AI enhances individual creativity but reduces the collective diversity of novel content" without Stata

| | |
|---|---|
| Study | Generative AI Enhances Individual Creativity but Reduces the Collective Diversity of Novel Content |
| Authors | Anil R. Doshi and Oliver P. Hauser, 2024 |
| Version used | arXiv v2 (January 2024), https://arxiv.org/abs/2312.00506v2. Version 3 and the article in Science Advances (https://doi.org/10.1126/sciadv.adn5290) print the same four main values |
| Census score before | 4 of 7: licensed software, every script on the chain to the main output needs Stata |
| Census score after | 7 of 7: runs from the authors' raw public data and matches; marks "our translation" and "similarity and DAT variables not rebuilt" |
| Date | 2026-12-23 |
| Done by | Sonnet 5.5 (claude-sonnet-5-5); second check by Opus 5.6 (claude-opus-5-6), under the census project's improvement protocol |
| Cost | 2.55 dollars at API list prices: 0.82 for the searches, the code and its checks and 1.73 for the second check and this repository |

## 1. Summary
The authors published raw data, processed data and code, and the code needs Stata. This improvement translates the part that produces the main regressions into R and Python. From the authors' processed data and from their raw data it gives all 72 printed cells of Table S3, among them the effect of up to five GenAI ideas on novelty (0.311) and usefulness (0.453). On the census scale the main output now runs from raw public data and matches.

## 2. What the authors published
A Dryad deposit (https://doi.org/10.5061/dryad.qfttdz0pm, CC0), mirrored at https://zenodo.org/records/11654403. It holds four Stata do-files, two Python files that run only inside Stata, the raw files of the experiment (writers and evaluators) and the processed files. The log and table folders are empty. The census found the deposit in November 2026 with searches of GitHub, Zenodo, Harvard Dataverse and the web; the OSF search did not answer. No other place was searched for this improvement.

## 3. What was improved
`improved/code/` holds the translation. One R script runs the regressions of the evaluators' two indices and six items on the three experimental conditions, with standard errors clustered by evaluator (the authors' Stata regression with `vce(cl eval_id)`). One Python script rebuilds, from the raw files, the tables that feed those regressions: the writer filters, the condition coding, the story ids and the evaluators' indices. Two scripts compare the rebuilt tables with the authors' processed files and the results with the printed table. `improved/test/` holds tests on made-up files.

## 4. How it was checked
- Table S3: 72 printed cells (coefficients, standard errors, constants, observations, F statistics, adjusted R-squared). All 72 agree at the printed digits, on the route from the processed data and on the route from the raw data.
- Sample: 3,519 evaluations, 293 writers (95, 100 and 98 by condition) and 600 evaluators, as printed.
- Main output: 0.3109 against 0.311 printed (gap 0.05 percent) and 0.4534 against 0.453 (gap 0.09 percent).
- The percents in the text, which no script of the authors computes: 8.07 and 9.03, printed as 8.1 and 9.0.
- The tables rebuilt from the raw files equal the authors' processed files on all 3,600 evaluator-story rows (story ids, the six items, the two indices) and on the 293 writers (story ids and conditions). The two routes differ by at most 2e-7 in any result, from single-precision storage in the authors' files.
- Second check by another agent, on the same day: it computed Table S3 with its own code from the processed files and from the raw files before it read this code, and got the same coefficients, standard errors, F statistics and adjusted R-squared to four decimals. It repaired one fault that stopped the R script on a computer without a package the instructions did not name. No result moved.

## 5. What it does not do
- It does not rebuild the writers' DAT scores or the story-similarity measures from the raw files. They need the GloVe vectors and a paid OpenAI key.
- It does not run the similarity regressions, the paper's second finding. The authors' processed file holds the similarity values, so those regressions could be run from it.
- It does not make the figures or the other tables of the do-files.
- The main values were compared with the text of the journal article. The journal's supplementary tables were not read.

## 6. Choices the paper does not state
Seven, in `improved/out/choices.tsv`. The ones that matter: Stata's small-sample correction for clustered standard errors, the F statistic as a clustered Wald statistic, and the step that drops three writers who admitted using AI (the authors' processed writers file already lacks them; the raw file has 296 writers and the step drops the same three).

## 7. How to get the data
The authors' package `GenAI_creativity_scripts.zip`, open access, CC0: https://zenodo.org/records/11654403 (mirror of https://doi.org/10.5061/dryad.qfttdz0pm). It holds the raw and the processed data. This repository holds no data.

## 8. How to run it
R 4.4 with haven and sandwich, Python 3 with pandas and numpy. Put the inner folder of the package at `improved/inputs/pkg`. From the folder `improved/`:

    Rscript code/main_from_processed.R inputs/pkg/already_processed_data out/s3_from_processed.tsv
    python3 code/prepare_from_raw.py inputs/pkg out/rebuilt
    Rscript code/main_from_processed.R out/rebuilt out/s3_from_raw.tsv
    Rscript code/compare_tables.R inputs/pkg/already_processed_data out/rebuilt out
    python3 code/check_against_paper.py
    python3 test/run_tests.py

A few seconds in all. The last command needs no data.

## 9. Files
`improved/code/` (four scripts), `improved/test/` (tests on made-up files), `improved/inputs/SOURCES.tsv` (addresses and sha256 of the authors' files), `improved/out/` (the two Table S3 results, `checks.txt`, `compare_tables.txt`, `choices.tsv`) and `improved/README.md`.
