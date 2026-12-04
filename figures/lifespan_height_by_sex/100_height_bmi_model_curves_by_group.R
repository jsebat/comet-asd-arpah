# 100_height_bmi_model_curves_by_group.R (JS / Claude 2026-11-25, COMET-ASD Figure 1A; Jon: show the adult decline of the high-BMI curve)
# Model-based height trajectories at the mean BMI of the top and bottom 30% (BMI Z +/-1.159), per group, using the BMI paper's Figure 1a
# model (Sacks session 99a_v2_ctl_bmi_trajectories.R, fixed_knots_c): bam(height Z ~ sex + source + s(age, cr, fixed knots) + same by BMI),
# REML, predicted with source = Clinical and averaged over sex. Per-group fits of separate BMI tails flatten in adults (adult Z is residualised
# on age + age^2 within sex and cohort); the joint model with a BMI-by-age smooth does not.
# Groups: controls (Hctl_test: clinical + 50,000 UK Biobank), idiopathic ASD (SSC probands, children), 16p11.2 del/dup, 22q11.2 del/dup
# (clinical + UK Biobank carriers). Knots 2,5,9,13,18,30,50,73 truncated to each group's age range (last knot = max age).
# Data: frozen v13 main 17_main_with_ukbb.R head on the full participant table (so SSC probands are scored), fill_gaps, UK Biobank seed.
# null model: none (descriptive curves).  Output (aggregate only): group_model_curves.csv
suppressPackageStartupMessages({ library(data.table); library(mgcv) })
MAIN <- Sys.getenv("MAIN_DIR"); WD <- getwd()
for (f in c("00_scoring.R", "00_select_visit.R", "growth_refs_lms.csv", "supp_bars_results.csv")) file.copy(file.path(MAIN, f), file.path(WD, f), overwrite = TRUE)
src <- readLines(file.path(MAIN, "17_main_with_ukbb.R")); L <- grep("^Hctl_plot <- ", src); stopifnot(length(L) == 1)
writeLines(src[1:L], file.path(WD, "17_head.R"))
Sys.setenv(ANALYSIS_TABLE = file.path(MAIN, "analysis_table_g2mh22q_unaffctl_2026-11-20.rds"), OUT_DIR = WD, VISIT_RULE = "fill_gaps")
source(file.path(WD, "17_head.R"))
ASDL <- "No CNV, autism (SSC proband)"
G <- rbind(Hctl_test[, .(group = "Controls", source, sex, age, y, BMI)],
           ch[locus == ASDL, .(group = "ASD", source, sex, age, y, BMI)],
           H[locus %in% LOCI, .(group = locus, source, sex, age, y, BMI)])
zt <- dnorm(qnorm(.7)) / .3
KN0 <- c(2, 5, 9, 13, 18, 30, 50, 73)
out <- rbindlist(lapply(c("Controls", "ASD", LOCI), function(g) {
  d <- G[group == g][, `:=`(sexf = factor(sex), source = factor(source))]
  amax <- max(d$age); kn <- c(KN0[KN0 < amax - 3], amax); k <- length(kn)
  f <- if (nlevels(d$source) > 1) y ~ sexf + source + s(age, bs = "cr", k = k) + s(age, bs = "cr", k = k, by = BMI) else
                                  y ~ sexf + s(age, bs = "cr", k = k) + s(age, bs = "cr", k = k, by = BMI)
  m <- bam(f, data = d, method = "REML", knots = list(age = kn))
  grid <- data.table(age = c(seq(2, 20, by = 0.25), seq(20.5, 73, by = 0.5)))[age <= amax]
  rbindlist(lapply(c(high = zt, low = -zt), function(bv) {
    g1 <- copy(grid)[, `:=`(sexf = factor("female", levels(d$sexf)), source = factor("Clinical", levels(d$source)), BMI = bv)]
    g2 <- copy(g1)[, sexf := factor("male", levels(d$sexf))]
    X <- (predict(m, g1, type = "lpmatrix") + predict(m, g2, type = "lpmatrix")) / 2
    fit <- as.vector(X %*% coef(m)); se <- sqrt(rowSums((X %*% vcov(m)) * X))
    sup <- sapply(grid$age, function(a) sum(abs(d$age - a) <= 5) >= 10)
    data.table(group = g, tail = names(bv), bmi_z = bv, age = grid$age, fit = fit, lo = fit - 1.96 * se, hi = fit + 1.96 * se, support = sup,
               n = nrow(d), n_ukbb = sum(d$source == "UK Biobank"), age_max = amax)
  }), idcol = "tail")
}))
fwrite(out, "group_model_curves.csv")
print(out[, .(n = n[1], n_ukbb = n_ukbb[1], age_max = age_max[1], fit10 = fit[which.min(abs(age - 10))], fit30 = fit[which.min(abs(age - 30))],
              fit60 = fit[which.min(abs(age - 60))]), by = .(group, tail)])
