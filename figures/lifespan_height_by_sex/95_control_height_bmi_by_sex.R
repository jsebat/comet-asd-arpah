# 95_control_height_bmi_by_sex.R (JS / Claude 2026-11-25, COMET-ASD Figure 1 panel A)
# Height trajectories of NON-CARRIER CONTROLS by BMI tail (>= 70th vs <= 30th centile), separately for females and males, ages 2-73.
# Data and scoring exactly as the Sacks v2 main run (v13_stable_visit_2026-11-22/main): sources lines 1-76 of that run's frozen
# 17_main_with_ukbb.R (same 00_scoring.R, 00_select_visit.R, analysis_table_job.rds, fill_gaps visit rule, UK Biobank seed), and uses
# its control set Hctl_test (clinical controls + 50,000 UK Biobank non-carriers).
# Curves: per sex x BMI tail, gam(y ~ s(log(age), k = 8), REML) = the smoother of the Sacks Fig. 1 panels; predicted on an age grid with
# 95% CI. BMI effect by age per sex: bam(y ~ s(age) + s(age, by = BMI)), and a sex difference test:
#   y ~ sex + s(age, by = sex) + s(age, k = 8, by = BMI) + s(age, k = 8, by = BMI_female)   -> P of the BMI_female smooth.
# Band slopes per sex: lm(y ~ BMI + age) within band.
# null model: none; parametric/smooth-term tests.
# Output (working directory, aggregate only): ctl_height_curves_by_sex.csv, ctl_bmi_effect_by_age_sex.csv, ctl_sex_tests.csv,
#   ctl_band_slopes_by_sex.csv, ctl_n_by_sex_tail_band.csv
suppressPackageStartupMessages({ library(data.table); library(mgcv) })
MAIN <- Sys.getenv("MAIN_DIR")
WD <- getwd()
for (f in c("00_scoring.R", "00_select_visit.R", "growth_refs_lms.csv", "supp_bars_results.csv")) file.copy(file.path(MAIN, f), file.path(WD, f), overwrite = TRUE)
src <- readLines(file.path(MAIN, "17_main_with_ukbb.R"))
L <- grep("^Hctl_plot", src); stopifnot(length(L) == 1)
writeLines(src[1:L], file.path(WD, "17_head.R"))
Sys.setenv(ANALYSIS_TABLE = file.path(MAIN, "analysis_table_job.rds"), OUT_DIR = WD)
source(file.path(WD, "17_head.R"))
C <- copy(Hctl_test)[, female := as.integer(sex == "female")]
C[, tail := tail_of(BMI)]
cat("controls:", nrow(C), "\n"); print(C[, .N, by = .(source, sex)])
K_CURVE <- as.integer(Sys.getenv("K_CURVE", "8")); AGE_MIN_CURVE <- as.numeric(Sys.getenv("AGE_MIN_CURVE", "2"))   # 2026-11-25 v3: stiffer curves from age 3 for the figure
grid <- data.table(age = c(seq(AGE_MIN_CURVE, 20, by = 0.25), seq(20.5, 73, by = 0.5)))
cur <- rbindlist(lapply(c("female", "male"), function(s) rbindlist(lapply(levels(C$tail), function(t) {
  d <- C[sex == s & tail == t & age >= AGE_MIN_CURVE]
  m <- gam(y ~ s(log(age), k = K_CURVE), data = d, method = "REML")
  p <- predict(m, grid, se.fit = TRUE)
  data.table(sex = s, tail = t, age = grid$age, fit = p$fit, lo = p$fit - 1.96 * p$se.fit, hi = p$fit + 1.96 * p$se.fit, n = nrow(d))
}))))
fwrite(cur, "ctl_height_curves_by_sex.csv")
eff <- rbindlist(lapply(c("female", "male"), function(s) {
  d <- C[sex == s]; m <- bam(y ~ s(age, k = 10) + s(age, k = 8, by = BMI), data = d, method = "REML")
  g <- copy(grid); g1 <- copy(g)[, BMI := 1]; g0 <- copy(g)[, BMI := 0]
  X1 <- predict(m, g1, type = "lpmatrix"); X0 <- predict(m, g0, type = "lpmatrix"); D <- X1 - X0
  e <- as.vector(D %*% coef(m)); se <- sqrt(rowSums((D %*% vcov(m)) * D))
  data.table(sex = s, age = g$age, bmi_effect = e, lo = e - 1.96 * se, hi = e + 1.96 * se, n = nrow(d))
}))
fwrite(eff, "ctl_bmi_effect_by_age_sex.csv")
C[, BMI_female := BMI * female]; C[, sexf := factor(sex)]
mt <- bam(y ~ sexf + s(age, k = 10, by = sexf) + s(age, k = 8, by = BMI) + s(age, k = 8, by = BMI_female), data = C, method = "REML")
st <- summary(mt)$s.table
tests <- data.table(test = rownames(st), edf = st[, "edf"], F = st[, "F"], p = st[, "p-value"], n = nrow(C))
BANDS <- list(`2-9` = c(2, 10), `10-18` = c(10, 19), `19-39` = c(19, 40), `40-73` = c(40, 74))
bs <- rbindlist(lapply(names(BANDS), function(b) {
  r <- BANDS[[b]]; d <- C[age >= r[1] & age < r[2]]
  out <- rbindlist(lapply(c("female", "male"), function(s) { x <- d[sex == s]; cf <- summary(lm(y ~ BMI + age, data = x))$coefficients
    data.table(band = b, sex = s, n = nrow(x), slope = cf["BMI", 1], se = cf["BMI", 2], p = cf["BMI", 4]) }))
  ci <- summary(lm(y ~ BMI * female + age * female, data = d))$coefficients["BMI:female", ]
  out[, `:=`(diff_female_minus_male = ci[1], se_diff = ci[2], p_diff = ci[4])]
}))
fwrite(bs, "ctl_band_slopes_by_sex.csv")
C[, band := cut(age, c(2, 10, 19, 40, 74), right = FALSE, labels = names(BANDS))]
fwrite(C[!is.na(tail), .N, by = .(sex, tail, band, source)][order(sex, tail, band, source)], "ctl_n_by_sex_tail_band.csv")
fwrite(tests, "ctl_sex_tests.csv")
# ---- Jon 2026-11-25: direct interaction tests in controls (outcome = height Z):
#   (1) BMI            : y ~ s(age) + BMI                                     (BMI main effect, age-constant)
#   (2) BMI x age      : y ~ s(age) + s(age, by = BMI)  vs (1)                 (does the BMI effect change with age?)
#   (3) BMI x sex      : y ~ sex + s(age, by = sex) + BMI + BMI:sex             (age-constant sex difference in the BMI effect)
#   (4) BMI x age x sex: (3) + s(age, by = BMI) + s(age, by = BMI_female)      vs (3) + s(age, by = BMI): does the AGE-VARYING BMI
#                        effect differ by sex? (P of the BMI_female smooth, and a likelihood-ratio test of the two nested models)
#   Parametric check with age bands (2-9, 10-18, 19-39, 40-73): lm y ~ band * BMI * sex + age within band (F tests of BMI:sex and
#   band:BMI:sex). Note: controls include SSC siblings and parents (family clustering not modelled here); UK Biobank adults dominate n.
pt <- function(m, term) { s <- summary(m)$p.table; s[term, ] }
m1 <- bam(y ~ s(age, k = 10) + BMI, data = C, method = "ML")
m2 <- bam(y ~ s(age, k = 10) + s(age, k = 8, by = BMI), data = C, method = "ML")
m3 <- bam(y ~ sexf + s(age, k = 10, by = sexf) + BMI + BMI_female, data = C, method = "ML")
m4a <- bam(y ~ sexf + s(age, k = 10, by = sexf) + s(age, k = 8, by = BMI) + BMI_female, data = C, method = "ML")
m4 <- bam(y ~ sexf + s(age, k = 10, by = sexf) + s(age, k = 8, by = BMI) + s(age, k = 8, by = BMI_female), data = C, method = "ML")
lr <- function(a0, a1) { d <- 2 * (as.numeric(logLik(a1)) - as.numeric(logLik(a0))); df <- sum(a1$edf) - sum(a0$edf); c(chisq = d, df = df, p = pchisq(d, max(df, 1), lower.tail = FALSE)) }
b1 <- pt(m1, "BMI"); b3 <- pt(m3, "BMI_female")
s4 <- summary(m4)$s.table; s2 <- summary(m2)$s.table
l2 <- lr(m1, m2); l4 <- lr(m4a, m4)
C[, bandf := cut(age, c(2, 10, 19, 40, 74), right = FALSE, labels = names(BANDS))]
ml0 <- lm(y ~ bandf * (BMI + female) + age:bandf, data = C)
ml1 <- lm(y ~ bandf * (BMI + female) + BMI:female + age:bandf, data = C)
ml2 <- lm(y ~ bandf * BMI * female + age:bandf, data = C)
a01 <- anova(ml0, ml1); a12 <- anova(ml1, ml2)
inter <- data.table(
  test = c("1. BMI (age-constant main effect)", "2. BMI x age (age-varying BMI effect vs constant; LRT)", "2. BMI x age (s(age):BMI smooth)",
           "3. BMI x sex (age-constant; female minus male)", "4. BMI x age x sex (LRT: sex-specific age-varying BMI effect)", "4. BMI x age x sex (s(age):BMI_female smooth)",
           "bands: BMI x sex (lm F)", "bands: BMI x sex x age band (lm F)"),
  estimate = c(b1[1], NA, NA, b3[1], NA, NA, NA, NA), se = c(b1[2], NA, NA, b3[2], NA, NA, NA, NA),
  stat = c(b1[3], l2["chisq"], s2[grep("BMI", rownames(s2)), "F"], b3[3], l4["chisq"], s4[grep("BMI_female", rownames(s4)), "F"], a01$F[2], a12$F[2]),
  df = c(NA, l2["df"], s2[grep("BMI", rownames(s2)), "edf"], NA, l4["df"], s4[grep("BMI_female", rownames(s4)), "edf"], a01$Df[2], a12$Df[2]),
  p = c(b1[4], l2["p"], s2[grep("BMI", rownames(s2)), "p-value"], b3[4], l4["p"], s4[grep("BMI_female", rownames(s4)), "p-value"], a01$`Pr(>F)`[2], a12$`Pr(>F)`[2]),
  n = nrow(C), n_female = sum(C$female), n_male = sum(1 - C$female))
fwrite(inter, "ctl_interaction_tests.csv"); print(inter)
# same tests without UK Biobank (clinical controls only: SSC/SVIP children and parents), as a check that UK Biobank does not drive them
Cc <- C[source == "Clinical"]
if (nrow(Cc) > 500) {
  c1 <- bam(y ~ s(age, k = 10) + BMI, data = Cc, method = "ML"); c2 <- bam(y ~ s(age, k = 10) + s(age, k = 8, by = BMI), data = Cc, method = "ML")
  c3 <- bam(y ~ sexf + s(age, k = 10, by = sexf) + BMI + BMI_female, data = Cc, method = "ML")
  c4a <- bam(y ~ sexf + s(age, k = 10, by = sexf) + s(age, k = 8, by = BMI) + BMI_female, data = Cc, method = "ML")
  c4 <- bam(y ~ sexf + s(age, k = 10, by = sexf) + s(age, k = 8, by = BMI) + s(age, k = 8, by = BMI_female), data = Cc, method = "ML")
  k2 <- lr(c1, c2); k4 <- lr(c4a, c4); q1 <- pt(c1, "BMI"); q3 <- pt(c3, "BMI_female")
  fwrite(data.table(test = c("1. BMI", "2. BMI x age (LRT)", "3. BMI x sex", "4. BMI x age x sex (LRT)"),
                    estimate = c(q1[1], NA, q3[1], NA), se = c(q1[2], NA, q3[2], NA), stat = c(q1[3], k2["chisq"], q3[3], k4["chisq"]),
                    df = c(NA, k2["df"], NA, k4["df"]), p = c(q1[4], k2["p"], q3[4], k4["p"]), n = nrow(Cc)), "ctl_interaction_tests_clinical_only.csv")
}
print(tests); print(bs)
# peak and adult values of the high-minus-low tail difference per sex
dd <- dcast(cur, sex + age ~ tail, value.var = "fit"); setnames(dd, 3:4, c("high", "low")); dd[, gap := high - low]
print(dd[, .(peak_gap = max(gap), age_at_peak = age[which.max(gap)], gap_at_30 = gap[which.min(abs(age - 30))], gap_at_50 = gap[which.min(abs(age - 50))],
             gap_at_65 = gap[which.min(abs(age - 65))], cross_age = { i <- which(age > age[which.max(gap)] & gap < 0); if (length(i)) age[min(i)] else NA_real_ }), by = sex])
