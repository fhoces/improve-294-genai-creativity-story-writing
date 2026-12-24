# Table S3 (evaluator creativity, three conditions), from the authors' processed files or from the tables rebuilt from the raw files.
# Translates 03_analysis.do lines 59-76 (frames, link, drops) and 140-168 (reg y ib1.condition, vce(cl eval_id)).
# Usage: Rscript code/main_from_processed.R <folder holding creators.dta and evaluators_stories.dta, or writers_chain.csv and evaluators_chain.csv> <outfile.tsv>
suppressMessages({library(haven); library(sandwich)})
args <- commandArgs(TRUE)
dir <- args[1]; outf <- args[2]
if (file.exists(file.path(dir, "writers_chain.csv"))) {        # rebuilt from raw (code/prepare_from_raw.py)
  w <- read.csv(file.path(dir, "writers_chain.csv"), stringsAsFactors = FALSE)
  e <- read.csv(file.path(dir, "evaluators_chain.csv"), stringsAsFactors = FALSE)
} else {                                                       # the authors' processed files
  w <- read_dta(file.path(dir, "creators.dta"))
  e <- read_dta(file.path(dir, "evaluators_stories.dta"))
}
w <- w[!(w$human_admitted %in% 1), ]                     # drop if human_admitted
m <- match(as.character(e$story_id), as.character(w$story_id))
e$condition <- as.integer(w$condition[m])
e <- e[!is.na(m), ]                                      # drop if mi(writers)
cat("writers:", nrow(w), " evaluator rows linked:", nrow(e), "\n")
print(table(w$condition))
ys <- c("eval_novel_index","eval_novel","eval_original","eval_rare",
        "eval_useful_index","eval_appropriate","eval_feasible","eval_publishable")
res <- data.frame()
for (y in ys) {
  d <- e[!is.na(e[[y]]), ]
  d$cond <- relevel(factor(d$condition), ref = "1")
  f <- lm(as.formula(paste(y, "~ cond")), data = d)
  G <- length(unique(d$eval_id))
  vc <- vcovCL(f, cluster = d$eval_id, type = "HC1", cadjust = TRUE)   # Stata: G/(G-1) * (N-1)/(N-k)
  b <- coef(f); se <- sqrt(diag(vc))
  # Stata's F(k-1, G-1) after vce(cl): Wald on the two condition dummies / 2
  R <- rbind(c(0,1,0), c(0,0,1))
  Fw <- as.numeric(t(R %*% b) %*% solve(R %*% vc %*% t(R)) %*% (R %*% b)) / 2
  res <- rbind(res, data.frame(outcome = y, b_cond2 = b[2], se_cond2 = se[2], b_cond3 = b[3], se_cond3 = se[3],
        constant = b[1], se_const = se[1], N = nobs(f), F = Fw, adjR2 = summary(f)$adj.r.squared, clusters = G))
}
write.table(res, outf, sep = "\t", quote = FALSE, row.names = FALSE)
print(res, digits = 4)
