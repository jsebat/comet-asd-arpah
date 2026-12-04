# COMET-ASD Figure 2, SRS: within-cohort controls (2026-11-21, Jon).  The SRS controls of the figure are SSC unaffected relatives
# (siblings and parents of autistic children).  Simons VIP also has SRS on non-carrier relatives of the 16p11.2 families, so the
# 16p11.2 carriers can be compared with controls from their own cohort.  22q11.2 carriers are all G2MH, which has no controls.
# Data: combined_srs_scq.rds of cnv-growth-bmi 60_combined_srs_scq_build.R (read only): SRS total, Box-Cox Z against SSC
#   unaffected relatives of the same form; BMI Z nearest the evaluation within 3 y; ages 4-65.
# 1. Are the two control groups alike?  SVIP non-carrier relatives vs SSC relatives: mean SRS Z (y ~ cohort + sex + age) and
#    BMI slope (y ~ cohort * BMI + sex + age; P = cohort:BMI), under 18, 18 and over, all ages.
# 2. CNV x BMI with each control group, same model as the figure's band model (y ~ cnv * BMI + sex + age), for 16p11.2 del and dup:
#      a. SVIP carriers vs SVIP non-carrier relatives          (within cohort)
#      b. SVIP + Searchlight carriers vs SVIP non-carriers     (carrier cohort intercepts)
#      c. the same carriers as b vs SSC relatives              (the comparison now in the figure, restricted to SVIP + Searchlight)
#    in the age bands of the figure (2-9, 10-18, 19+), under 18, and all ages.  No minimum-n rule here; n is printed.
#   # null model: none; Wald tests of the model coefficients.
# RUNS ON EXPANSE (light; login node) in comet_asd_arpah/fig2_srs_svipctl_2026-11-21.  Output: srs_svip_controls.csv (aggregate).
suppressPackageStartupMessages(library(data.table)); options(width = 250)
C <- readRDS("/expanse/projects/sebat1/jsebat/cnv_bmi_autistic_traits/derived/Jon/Claude/CNV_growth_trajectories_data/combined_srs_scq.rds")
C <- C[pheno == "SRS"]
cat("== SRS rows by cohort and group\n"); print(dcast(C[, .N, by = .(locus, cohort)], locus ~ cohort, value.var = "N", fill = 0))
SETS <- list("2-9" = c(2, 10), "10-18" = c(10, 19), "19+" = c(19, 200), "under 18" = c(0, 18), "18 and over" = c(18, 200), "all ages" = c(0, 200))
sub <- function(x, s) x[age >= SETS[[s]][1] & age < SETS[[s]][2]]
ctlS <- C[locus == "SSC relative"]; ctlV <- C[locus == "Non-carrier relative" & cohort == "SVIP"]
cat("\n== controls by age set\n"); print(rbindlist(lapply(names(SETS), function(s) data.table(set = s, SSC_relatives = nrow(sub(ctlS, s)), SVIP_noncarriers = nrow(sub(ctlV, s)), SVIP_median_age = median(sub(ctlV, s)$age)))))
# ---- 1. the two control groups
r1 <- rbindlist(lapply(c("under 18", "18 and over", "all ages"), function(s) { x <- rbind(sub(ctlS, s), sub(ctlV, s))[, svip := as.numeric(cohort == "SVIP")]
  if (sum(x$svip) < 15) return(NULL)
  a <- summary(lm(y ~ svip + sex + age, x))$coefficients["svip", ]; m <- lm(y ~ svip * BMI + sex + age, x); cf <- summary(m)$coefficients; B <- coef(m); V <- vcov(m)
  data.table(set = s, n_SSC = sum(x$svip == 0), n_SVIP = sum(x$svip == 1), mean_diff_SVIP_minus_SSC = a[1], mean_se = a[2], mean_p = a[4],
             slope_SSC = B[["BMI"]], se_SSC = sqrt(V["BMI", "BMI"]), slope_SVIP = B[["BMI"]] + B[["svip:BMI"]], se_SVIP = sqrt(V["BMI", "BMI"] + V["svip:BMI", "svip:BMI"] + 2 * V["BMI", "svip:BMI"]),
             slope_diff = cf["svip:BMI", 1], slope_diff_se = cf["svip:BMI", 2], slope_diff_p = cf["svip:BMI", 4]) }))
cat("\n== 1. SVIP non-carrier relatives vs SSC relatives (SRS Z; BMI slope)\n"); print(r1[, lapply(.SD, function(v) if (is.numeric(v)) signif(v, 3) else v)])
# ---- 2. CNV x BMI with each control group
fit <- function(car, ctl, lab, G, s) { c1 <- sub(car, s); k0 <- sub(ctl, s); if (nrow(c1) < 10 || nrow(k0) < 10) return(NULL)
  x <- rbind(c1[, .(y, BMI, sex, age, cnv = 1, cg = cohort)], k0[, .(y, BMI, sex, age, cnv = 0, cg = "ref")])[, `:=`(cg = relevel(factor(cg), "ref"), cnvBMI = cnv * BMI)]
  m <- lm(y ~ cg + BMI + cnvBMI + sex + age, x); B <- coef(m); V <- vcov(m); cf <- summary(m)$coefficients
  data.table(comparison = lab, group = G, set = s, n_carriers = nrow(c1), n_controls = nrow(k0), slope_controls = B[["BMI"]], se_controls = sqrt(V["BMI", "BMI"]),
             slope_carriers = B[["BMI"]] + B[["cnvBMI"]], se_carriers = sqrt(V["BMI", "BMI"] + V["cnvBMI", "cnvBMI"] + 2 * V["BMI", "cnvBMI"]), diff = cf["cnvBMI", 1], se_diff = cf["cnvBMI", 2], p_diff = cf["cnvBMI", 4]) }
r2 <- rbindlist(lapply(c("16p11.2 del", "16p11.2 dup"), function(G) rbindlist(lapply(names(SETS), function(s) rbind(
  fit(C[locus == G & cohort == "SVIP"], ctlV, "a. SVIP carriers vs SVIP non-carriers", G, s),
  fit(C[locus == G & cohort %in% c("SVIP", "Searchlight")], ctlV, "b. SVIP + Searchlight carriers vs SVIP non-carriers", G, s),
  fit(C[locus == G & cohort %in% c("SVIP", "Searchlight")], ctlS, "c. SVIP + Searchlight carriers vs SSC relatives", G, s))))))
setorder(r2, group, comparison); fwrite(rbind(r2, r1, fill = TRUE), "srs_svip_controls.csv")
cat("\n== 2. CNV x BMI on SRS, 16p11.2, by control group\n"); print(r2[, .(comparison = substr(comparison, 1, 2), group, set, n_car = n_carriers, n_ctl = n_controls, ctl = round(slope_controls, 3), se_ctl = round(se_controls, 3),
  car = round(slope_carriers, 3), diff = round(diff, 3), se = round(se_diff, 3), p = signif(p_diff, 2))], nrows = 100)
