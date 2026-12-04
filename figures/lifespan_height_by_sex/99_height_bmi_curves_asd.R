# 99_height_bmi_curves_asd.R (JS / Claude 2026-11-25, COMET-ASD Figure 1 panel A, Jon: add idiopathic ASD as a 6th group)
# Idiopathic ASD = SSC probands without a 16p11.2/22q11.2 CNV (locus "No CNV, autism (SSC proband)" in the v13 participant table;
# the five-group run excluded them). Same frozen 17_main_with_ukbb.R head as 98 (scoring, fill_gaps visit rule, UK Biobank seed), but
# with the full participant table so the probands are scored too. Outputs:
#   asd_height_curves.csv   - curves for ASD and (as a consistency check against 98) controls, same smoother (K_CURVE) as 98
#   asd_band_tests.csv      - BMI slope in ASD vs controls per childhood band, lm(y ~ asd * BMI + sex + age) as band_slopes() of 17
#   asd_n.csv
# null model: none; t test of the asd x BMI coefficient.
suppressPackageStartupMessages({ library(data.table); library(mgcv) })
MAIN <- Sys.getenv("MAIN_DIR"); WD <- getwd(); K <- as.integer(Sys.getenv("K_CURVE", "4"))
for (f in c("00_scoring.R", "00_select_visit.R", "growth_refs_lms.csv", "supp_bars_results.csv")) file.copy(file.path(MAIN, f), file.path(WD, f), overwrite = TRUE)
src <- readLines(file.path(MAIN, "17_main_with_ukbb.R")); L <- grep("^Hctl_plot", src); stopifnot(length(L) == 1)
writeLines(src[1:L], file.path(WD, "17_head.R"))
Sys.setenv(ANALYSIS_TABLE = file.path(MAIN, "analysis_table_g2mh22q_unaffctl_2026-11-20.rds"), OUT_DIR = WD)
source(file.path(WD, "17_head.R"))
ASDL <- "No CNV, autism (SSC proband)"
cat("clinical rows by locus after scoring:\n"); print(ch[, .N, by = locus])
G <- rbind(Hctl_test[, .(group = "Controls", source, age, y, BMI, sex)], ch[locus == ASDL, .(group = "ASD", source, age, y, BMI, sex)])
G[, tail := tail_of(BMI)]
grid <- c(seq(2, 20, by = 0.25), seq(20.5, 73, by = 0.5))
cur <- rbindlist(lapply(c("Controls", "ASD"), function(g) rbindlist(lapply(levels(G$tail), function(t) {
  d <- G[group == g & tail == t & !is.na(tail)]
  m <- gam(y ~ s(log(age), k = K), data = d, method = "REML")
  p <- predict(m, data.table(age = grid), se.fit = TRUE)
  sup <- sapply(grid, function(a) sum(abs(d$age - a) <= 5) >= 5)
  data.table(group = g, tail = t, age = grid, fit = p$fit, lo = p$fit - 1.96 * p$se.fit, hi = p$fit + 1.96 * p$se.fit, support = sup, n = nrow(d))
}))))
fwrite(cur, "asd_height_curves.csv")
BANDS <- list(`2-9` = c(2, 10), `10-18` = c(10, 19))
bt <- rbindlist(lapply(names(BANDS), function(b) {
  r <- BANDS[[b]]; x <- G[age >= r[1] & age < r[2]][, asd := as.integer(group == "ASD")]
  cf <- summary(lm(y ~ asd * BMI + sex + age, data = x))$coefficients
  data.table(band = b, n_asd = x[asd == 1, .N], n_controls = x[asd == 0, .N],
             slope_controls = cf["BMI", 1], slope_asd = cf["BMI", 1] + cf["asd:BMI", 1],
             diff = cf["asd:BMI", 1], se_diff = cf["asd:BMI", 2], p_diff = cf["asd:BMI", 4])
}))
fwrite(bt, "asd_band_tests.csv"); print(bt)
fwrite(G[!is.na(tail), .N, by = .(group, tail)], "asd_n.csv"); print(G[!is.na(tail), .N, by = .(group, tail)])
