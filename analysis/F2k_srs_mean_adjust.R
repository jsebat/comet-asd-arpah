# COMET-ASD Figure 2, SRS: adjust the group means by the control means of each kind of cohort (2026-11-21, Jon).
# The SRS Z of the figure is scaled against SSC unaffected relatives.  Relatives in the gene-first cohorts score differently from
# SSC relatives, so the gene-first cohorts are re-centred on their own controls:
#   offset(form) = mean SRS Z of Simons VIP non-carrier relatives minus SSC relatives, within SRS form (child, adult),
#                  from y ~ svip + sex + age in the controls of that form;
#   adjusted y   = y - offset(form) for every participant of a gene-first cohort (G2MH, Simons VIP, Simons Searchlight);
#                  SSC participants (carriers and relatives) are unchanged.
#   Simons VIP is the only gene-first cohort with SRS and BMI on controls, so its offset stands in for G2MH and Searchlight.
# Then the band model of the figure is refitted on the adjusted scores (F2h_bands.R: y ~ cg + BMI + cnv:BMI + sex + age, controls =
# SSC relatives; bands 2-9, 10-18, 19+; < 15 carriers or < 30 controls omitted), and the carrier means are printed before and after.
#   # null model: none; Wald tests of the model coefficients.
# RUNS ON EXPANSE (light; login node) in comet_asd_arpah/fig2_srs_meanadj_2026-11-21.  Output: srs_mean_adjusted.csv (aggregate).
suppressPackageStartupMessages(library(data.table)); options(width = 250)
C <- readRDS("/expanse/projects/sebat1/jsebat/cnv_bmi_autistic_traits/derived/Jon/Claude/CNV_growth_trajectories_data/combined_srs_scq.rds")[pheno == "SRS"]
LOC <- c("16p11.2 del", "16p11.2 dup", "22q11.2 del", "22q11.2 dup"); GF <- c("G2MH", "SVIP", "Searchlight")
K <- C[locus %in% c("SSC relative", "Non-carrier relative")][, svip := as.numeric(cohort == "SVIP")]
off <- K[, { cf <- summary(lm(y ~ svip + sex + age))$coefficients["svip", ]; .(n_SSC = sum(svip == 0), n_SVIP = sum(svip == 1), offset = cf[1], se = cf[2], p = cf[4]) }, by = form2]
cat("== offset: Simons VIP non-carrier relatives minus SSC relatives, SRS Z, by form\n"); print(off)
C[, y_raw := y][cohort %in% GF, y := y_raw - off$offset[match(form2, off$form2)]]
B3 <- c(2, 10, 19, 200); L3 <- c("2-9", "10-18", "19+"); ctl <- C[locus == "SSC relative"]
band <- function(G, v) rbindlist(lapply(1:3, function(b) { c1 <- C[locus == G & age >= B3[b] & age < B3[b + 1]]; k0 <- ctl[age >= B3[b] & age < B3[b + 1]]
  if (nrow(c1) < 15 || nrow(k0) < 30) return(NULL)
  x <- rbind(c1[, .(y = get(v), BMI, sex, age, cnv = 1, cg = paste(cohort, locus))], k0[, .(y = get(v), BMI, sex, age, cnv = 0, cg = "ref")])[, `:=`(cg = relevel(factor(cg), "ref"), cnvBMI = cnv * BMI)]
  m <- lm(y ~ cg + BMI + cnvBMI + sex + age, x); cf <- summary(m)$coefficients; m1 <- lm(y ~ cnv + BMI + cnvBMI + sex + age, x); c1f <- summary(m1)$coefficients
  data.table(group = G, age_bin = L3[b], n_carriers = nrow(c1), n_controls = nrow(k0), carrier_mean_minus_controls = mean(c1[[v]]) - mean(k0[[v]]),
             diff = cf["cnvBMI", 1], se = cf["cnvBMI", 2], p = cf["cnvBMI", 4], diff_one_carrier_term = c1f["cnvBMI", 1], p_one_carrier_term = c1f["cnvBMI", 4]) }))
R <- merge(rbindlist(lapply(LOC, band, v = "y_raw")), rbindlist(lapply(LOC, band, v = "y")), by = c("group", "age_bin", "n_carriers", "n_controls"), suffixes = c("_before", "_after"), sort = FALSE)
fwrite(R, "srs_mean_adjusted.csv")
cat("\n== SRS band model before and after the mean adjustment (model of the figure: cohort-specific carrier intercepts)\n")
print(R[, .(group, age_bin, n_car = n_carriers, mean_before = round(carrier_mean_minus_controls_before, 2), mean_after = round(carrier_mean_minus_controls_after, 2),
            diff_before = round(diff_before, 3), p_before = signif(p_before, 2), diff_after = round(diff_after, 3), p_after = signif(p_after, 2))])
cat("\n== the same with ONE carrier intercept (no cohort terms), where a cohort offset can matter\n")
print(R[, .(group, age_bin, diff_before = round(diff_one_carrier_term_before, 3), p_before = signif(p_one_carrier_term_before, 2), diff_after = round(diff_one_carrier_term_after, 3), p_after = signif(p_one_carrier_term_after, 2))])
