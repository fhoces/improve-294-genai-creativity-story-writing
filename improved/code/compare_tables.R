# Row-by-row comparison of the rebuilt chain tables with the authors' shipped processed files, and of the two Table S3 outputs.
# Usage: Rscript code/compare_tables.R <folder of the processed files> <folder of the rebuilt tables> <out folder>. Also writes <out folder>/compare_tables.txt.
suppressMessages(library(haven))
args <- commandArgs(TRUE); proc <- args[1]; reb <- args[2]; outdir <- args[3]
sink(file.path(outdir, "compare_tables.txt"), split = TRUE)
sw <- read_dta(file.path(proc, "creators.dta")); se <- read_dta(file.path(proc, "evaluators_stories.dta"))
rw <- read.csv(file.path(reb, "writers_chain.csv"), stringsAsFactors = FALSE); re <- read.csv(file.path(reb, "evaluators_chain.csv"), stringsAsFactors = FALSE)
cat("== writers ==\n")
rw_kept <- rw[rw$human_admitted == 0, ]
cat("shipped rows:", nrow(sw), " rebuilt rows after dropping human_admitted:", nrow(rw_kept), "\n")
cat("shipped rows flagged human_admitted:", sum(sw$human_admitted %in% 1), "\n")
cat("same story_id set:", setequal(sw$story_id, rw_kept$story_id), "\n")
m <- match(sw$story_id, rw_kept$story_id)
cat("condition equal on all shipped rows:", all(as.integer(sw$condition) == rw_kept$condition[m], na.rm = FALSE), "\n")
cat("rebuilt story ids not in shipped (the dropped writers):", sum(!rw$story_id %in% sw$story_id), " of which flagged:", sum(rw$human_admitted[!rw$story_id %in% sw$story_id]), "\n")
cat("== evaluators ==\n")
cat("shipped rows:", nrow(se), " rebuilt rows:", nrow(re), "\n")
key_s <- paste(se$eval_id, se$story_number); key_r <- paste(re$eval_id, re$story_number)
cat("same (eval_id, story_number) keys:", setequal(key_s, key_r), "\n")
j <- match(key_s, key_r)
for (v in c("story_id","eval_novel","eval_original","eval_rare","eval_appropriate","eval_feasible","eval_publishable","eval_novel_index","eval_useful_index")) {
  a <- se[[v]]; b <- re[[v]][j]
  if (is.character(a)) ok <- all(a == b, na.rm = TRUE) else ok <- all(abs(as.numeric(a) - as.numeric(b)) < 1e-4, na.rm = TRUE)
  na_same <- all(is.na(a) == is.na(b))
  cat(sprintf("%-20s equal: %s   missing pattern equal: %s\n", v, ok, na_same))
}
cat("== Table S3 from processed vs from raw ==\n")
a <- read.delim(file.path(outdir, "s3_from_processed.tsv")); b <- read.delim(file.path(outdir, "s3_from_raw.tsv"))
cat("max abs difference over all numeric columns:", max(abs(as.matrix(a[,-1]) - as.matrix(b[,-1]))), "\n")
sink()
