# 98_height_bmi_curves_by_genotype.R (JS / Claude 2026-11-25, COMET-ASD Figure 1 panel A, Jon: genotype instead of sex)
# Height Z by age for high (>= 70th centile) vs low (<= 30th centile) BMI, per group: non-carrier controls, 16p11.2 del/dup, 22q11.2 del/dup.
# Data and scoring exactly as the Sacks v2 main run (v13_stable_visit_2026-11-22/main): sources the frozen 17_main_with_ukbb.R up to the
# Hctl_plot line (same analysis_table_job.rds, fill_gaps, UK Biobank seed). Controls = Hctl_test (clinical + 50,000 UK Biobank non-carriers);
# carriers = clinical + UK Biobank carriers (H). Curves: gam(y ~ s(log(age), k = K), REML) per group x BMI tail (the smoother of the
# Sacks Fig. 1 panels), predicted on an age grid with 95% CI; 'support' = >= 5 people of that group and tail within +/- 5 years.
# null model: none (descriptive curves; the CNV x BMI tests come from the v13 run's cnv_x_bmi_all_ages.csv and bmi_slope_by_band).
# Output (aggregate only): geno_height_curves.csv, geno_n_by_tail.csv
suppressPackageStartupMessages({ library(data.table); library(mgcv) })
MAIN <- Sys.getenv("MAIN_DIR"); WD <- getwd(); K <- as.integer(Sys.getenv("K_CURVE", "6"))
for (f in c("00_scoring.R", "00_select_visit.R", "growth_refs_lms.csv", "supp_bars_results.csv")) file.copy(file.path(MAIN, f), file.path(WD, f), overwrite = TRUE)
src <- readLines(file.path(MAIN, "17_main_with_ukbb.R")); L <- grep("^Hctl_plot", src); stopifnot(length(L) == 1)
writeLines(src[1:L], file.path(WD, "17_head.R"))
Sys.setenv(ANALYSIS_TABLE = file.path(MAIN, "analysis_table_job.rds"), OUT_DIR = WD)
source(file.path(WD, "17_head.R"))
G <- rbind(Hctl_test[, .(group = "Controls", source, age, y, BMI)], H[locus %in% LOCI, .(group = locus, source, age, y, BMI)])
G[, tail := tail_of(BMI)]; G <- G[!is.na(tail)]
grid <- c(seq(2, 20, by = 0.25), seq(20.5, 73, by = 0.5))
cur <- rbindlist(lapply(c("Controls", LOCI), function(g) rbindlist(lapply(levels(G$tail), function(t) {
  d <- G[group == g & tail == t]
  m <- gam(y ~ s(log(age), k = K), data = d, method = "REML")
  p <- predict(m, data.table(age = grid), se.fit = TRUE)
  sup <- sapply(grid, function(a) sum(abs(d$age - a) <= 5) >= 5)
  data.table(group = g, tail = t, age = grid, fit = p$fit, lo = p$fit - 1.96 * p$se.fit, hi = p$fit + 1.96 * p$se.fit, support = sup, n = nrow(d))
}))))
fwrite(cur, "geno_height_curves.csv")
G[, band := cut(age, c(2, 10, 19, 40, 74), right = FALSE, labels = c("2-9", "10-18", "19-39", "40-73"))]
fwrite(G[, .N, by = .(group, tail, band, source)][order(group, tail, band, source)], "geno_n_by_tail.csv")
print(cur[, .(n = n[1], ages_supported = sum(support)), by = .(group, tail)])
