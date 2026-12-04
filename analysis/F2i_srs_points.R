# COMET-ASD Figure 2 (cross-sectional), row 2: SRS against BMI for each genotype, ages under 18 (2026-11-21, Jon: the pooled
# "SRS vs BMI" panel of the earlier layout, drawn once per genotype).  This script prepares the points; it adds no new test.
#   Points: SRS Box-Cox Z (51b_cog_panels_boxcox_combined.R), rows with age < 18, age-adjusted within group exactly as in
#   F2e_prepare.R (y_adj = y minus the centred age smooth of gam(y ~ s(age) + BMI [+ cohort for carriers])).
#   Statistics printed in the panels are the per-genotype rows of fig2_panel_fg_srs_under18.csv (F2e_prepare.R): carrier slope and
#   CNV x BMI against SSC unaffected siblings, y ~ is_cnv + s(age, by = is_cnv) + s(age, by = BMI) + cnvBMI + carrier cohort.
#   # null model: none; Wald test of the cnvBMI coefficient (F2e_prepare.R).
# RUNS ON EXPANSE (light; login node) in comet_asd_arpah/fig2_bands3_2026-11-21.
# Output: srs_points_under18.RData (participant-level points, no identifiers; stays on Expanse).
suppressPackageStartupMessages({ library(data.table); library(mgcv) })
U18 <- "/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_under18_2026-11-21"
LOC <- c("16p11.2 del", "16p11.2 dup", "22q11.2 del", "22q11.2 dup")
e <- new.env(); load(file.path(U18, "cog_panels_boxcox_combined.RData"), e)
X <- e$X[pheno == "SRS" & age < 18]
X[, y_adj := { m <- gam(as.formula(paste("y ~ s(age, k = 8) + BMI", if (grp[1] %in% LOC && uniqueN(cohort) > 1) "+ factor(cohort)" else "")), data = .SD, method = "REML"); tt <- predict(m, type = "terms")
  y - tt[, "s(age)"] - (if ("factor(cohort)" %in% colnames(tt)) tt[, "factor(cohort)"] else 0) }, by = grp]
XL <- e$XL
fitline <- function(x) { m <- lm(y_adj ~ BMI, data = x); nd <- data.frame(BMI = seq(max(XL[1], min(x$BMI)), min(XL[2], max(x$BMI)), length.out = 50)); cbind(nd, as.data.frame(predict(m, nd, se.fit = TRUE)[1:2])) }
SP <- X[, .(grp, BMI, y_adj)]
SF <- rbindlist(lapply(unique(X$grp), function(g) cbind(grp = g, fitline(X[grp == g]))))
SR <- fread(file.path(U18, "fig2_panel_fg_srs_under18.csv"))
stopifnot(all(SR[group %in% LOC, n] == SP[, .N, by = grp][match(SR[group %in% LOC, group], grp), N]))   # same carriers as the tests of F2e
print(SP[, .N, by = grp]); print(SR[, .(group, n, slope, se, diff, diff_se, diff_p)])
save(SP, SF, SR, XL, file = "srs_points_under18.RData"); cat("srs_points_under18.RData written\n")
