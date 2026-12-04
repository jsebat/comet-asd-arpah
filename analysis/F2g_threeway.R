# COMET-ASD Figure 2: CNV x BMI x age on the participant data, full age range, one model per genotype (2026-11-21, Jon:
# "use the full age ranges and test the interaction in the full data", not the band estimates).
# Head circumference (panel e): carriers of one genotype + non-carrier controls, ages 2-73 (dh of 17_main_with_ukbb.R, corrected
#   controls, via the frozen 82_growth_blocks_v2.R):
#     y ~ cnv * BMI * age + sex            printed P = cnv:BMI:age (1 df, age in years, linear)
# SRS (panel f): Box-Cox Z of 51b_cog_panels_boxcox_combined.R, carriers of one genotype + SSC unaffected relatives, all ages;
#   the carrier term is cohort-specific (cg), as in F2f_crosssec.R:
#     y ~ cg + BMI * age + cnv:age + cnv:BMI + cnv:BMI:age + sex
# Checks printed beside it: the same model with log(age), and with the age bands of the figure as a factor (F test of
# cnv:BMI:band on the participant data, all bands, no minimum n).
#   # null model: none; Wald / F tests of the three-way coefficients.
# RUNS ON EXPANSE in comet_asd_arpah/fig2_threeway_2026-11-21.  Output: fig2_cnv_bmi_age_threeway.csv (aggregate).
Sys.setenv(MAKE_BLOCKS = "0", VARIANT = "comet_fig2")
source("82_growth_blocks_v2.R")
BANDS <- c(2, 10, 19, 40, 74); BLABS <- c("2-9", "10-18", "19-39", "40-73")
tw <- function(x, cog) { x <- copy(x)[, `:=`(lage = log(age), band = cut(age, BANDS, labels = BLABS, right = FALSE))][!is.na(band)]
  one <- function(v) { f <- if (cog) sprintf("y ~ cg + BMI * %s + cnv:%s + cnv:BMI + cnv:BMI:%s + sex", v, v, v) else sprintf("y ~ cnv * BMI * %s + sex", v)
    cf <- summary(lm(as.formula(f), data = x))$coefficients; cf[grep("BMI.*cnv.*:|cnv.*BMI.*:|BMI:.*:cnv|cnv:BMI:", rownames(cf)), , drop = FALSE] }
  a <- one("age"); l <- one("lage"); stopifnot(nrow(a) == 1, nrow(l) == 1)
  x[, band := droplevels(band)]
  f1 <- if (cog) "y ~ cg + BMI * band + cnv:band + cnv:BMI + sex + age" else "y ~ cnv * BMI + BMI * band + cnv:band + sex + age"
  fb <- anova(lm(as.formula(f1), data = x), lm(as.formula(paste(f1, "+ cnv:BMI:band")), data = x))
  data.table(n_carriers = sum(x$cnv == 1), n_controls = sum(x$cnv == 0), age_min = min(x$age), age_max = max(x$age),
             est_per_year = a[1, 1], se = a[1, 2], p_age_linear = a[1, 4], est_per_log_age = l[1, 1], p_log_age = l[1, 4], band_F_df = fb$Df[2], p_band_factor = fb$`Pr(>F)`[2]) }
hcr <- rbindlist(lapply(LOCI, function(G) cbind(outcome = "Head circumference", group = G,
  tw(rbind(dh[locus == "No CNV", .(y, BMI, sex, age, cnv = 0)], dh[locus == G, .(y, BMI, sex, age, cnv = 1)]), FALSE))))
e <- new.env(); load(file.path(WD, "cog_panels_boxcox_combined.RData"), e); X <- e$X[pheno == "SRS"]
srr <- rbindlist(lapply(LOCI, function(G) cbind(outcome = "SRS", group = G,
  tw(rbind(X[grp == "Unaffected relatives", .(y, BMI, sex, age, cnv = 0, cg = "ref")], X[grp == G, .(y, BMI, sex, age, cnv = 1, cg = paste(cohort, grp))])[, cg := relevel(factor(cg), "ref")], TRUE))))
R3 <- rbind(hcr, srr); fwrite(R3, file.path(WD, "fig2_cnv_bmi_age_threeway.csv"))
options(width = 250); cat("\n== CNV x BMI x age, participant data, full age range\n"); print(R3[, lapply(.SD, function(v) if (is.numeric(v)) signif(v, 3) else v)])
