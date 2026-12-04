# COMET-ASD Figure 2 (cross-sectional), rows 2-3: BMI effect by age band, one genotype against controls, THREE bands
# (2-9, 10-18, 19+; Jon, 2026-11-21: the 19-39 and 40-73 bands are merged), and the results table of the figure.
# Within each age band, one least-squares model per genotype (band_slopes of 17_main_with_ukbb.R, with the bands changed):
#     head circumference   y ~ cnv + BMI + cnv:BMI + sex + age        (carriers of the genotype + non-carrier controls)
#     SRS                  y ~ cg  + BMI + cnv:BMI + sex + age        (cg = carrier cohort x genotype, controls = reference;
#                                                                      carriers come from several cohorts, as in 51b)
#   control slope = BMI coefficient; carrier slope = BMI + cnv:BMI; P = cnv:BMI.  Bands with < 15 carriers or < 30 controls
#   are omitted (rule of 17).
# Heterogeneity across the bands, per outcome and genotype: Cochran's Q of the cnv:BMI estimates (inverse-variance weights,
#   df = bands - 1).  The bands hold different people, so the estimates are independent.
# Row 1 (CNV x BMI on head circumference, ages < 18) is read from fig2_under18_2026-11-21 (F2e_prepare.R).
#   # null model: none; Wald tests of the model coefficients, chi-square test of Q.
# RUNS ON EXPANSE in comet_asd_arpah/fig2_bands3_2026-11-21.  Output: fig2_bands_by_genotype.csv, Figure2_results_table.md
# (aggregate), hc_rows.rds (participant-level head-circumference rows; stays on Expanse).
Sys.setenv(MAKE_BLOCKS = "0", VARIANT = "comet_fig2")
source("82_growth_blocks_v2.R")
U18 <- "/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_under18_2026-11-21"
B3 <- c(2, 10, 19, 74); L3 <- c("2-9", "10-18", "19+")
saveRDS(dh[, .(locus, age, sex, y, BMI)], file.path(WD, "hc_rows.rds"))
band3 <- function(oc, G, car, ctl) rbindlist(lapply(1:3, function(b) {
  c1 <- car[age >= B3[b] & age < B3[b + 1]]; k0 <- ctl[age >= B3[b] & age < B3[b + 1]]
  if (nrow(c1) < 15 || nrow(k0) < 30) return(NULL)
  x <- rbind(c1, k0)[, `:=`(cg = relevel(factor(cg), "ref"), cnvBMI = cnv * BMI)]
  m <- lm(y ~ cg + BMI + cnvBMI + sex + age, data = x); B <- coef(m); V <- vcov(m); cf <- summary(m)$coefficients
  data.table(outcome = oc, group = G, age_bin = L3[b], n_carriers = nrow(c1), n_controls = nrow(k0), slope_controls = B[["BMI"]], se_controls = sqrt(V["BMI", "BMI"]),
             slope_carriers = B[["BMI"]] + B[["cnvBMI"]], se_carriers = sqrt(V["BMI", "BMI"] + V["cnvBMI", "cnvBMI"] + 2 * V["BMI", "cnvBMI"]),
             diff = B[["cnvBMI"]], se_diff = cf["cnvBMI", 2], p_diff = cf["cnvBMI", 4], p_controls = cf["BMI", 4], carrier_cohorts = paste(sort(unique(c1$coh)), collapse = "+"))
}))
# head circumference: one carrier level (cg = "CNV"), so cg is the cnv term of 17
hc <- rbindlist(lapply(LOCI, function(G) band3("Head circumference", G, dh[locus == G, .(y, BMI, sex, age, cnv = 1, cg = "CNV", coh = "clinical cohorts")], dh[locus == "No CNV", .(y, BMI, sex, age, cnv = 0, cg = "ref", coh = "ref")])))
e <- new.env(); load(file.path(WD, "cog_panels_boxcox_combined.RData"), e); X <- e$X[pheno == "SRS"]
sr <- rbindlist(lapply(LOCI, function(G) band3("SRS", G, X[grp == G, .(y, BMI, sex, age, cnv = 1, cg = paste(cohort, grp), coh = cohort)], X[grp == "Unaffected relatives", .(y, BMI, sex, age, cnv = 0, cg = "ref", coh = "ref")])))
BS <- rbind(hc, sr)
het <- BS[, { w <- 1 / se_diff^2; m <- sum(w * diff) / sum(w); q <- sum(w * (diff - m)^2)
  .(het_bands = paste(age_bin, collapse = ", "), het_Q = q, het_df = .N - 1L, het_p = if (.N > 1) pchisq(q, .N - 1, lower.tail = FALSE) else NA_real_) }, by = .(outcome, group)]
BS <- merge(BS, het, by = c("outcome", "group"), sort = FALSE)
fwrite(BS, file.path(WD, "fig2_bands_by_genotype.csv"))
r1 <- fread(file.path(U18, "fig2_panel_abcd_cnv_x_bmi_under18.csv"))
options(width = 250); print(r1); print(BS[, .(outcome, group, age_bin, n_carriers, n_controls, ctl = round(slope_controls, 3), car = round(slope_carriers, 3), diff = round(diff, 3), se = round(se_diff, 3), p = signif(p_diff, 2), het_p = signif(het_p, 2))], nrows = 100)
# ---- results table (Markdown; aggregate numbers only)
f3 <- function(x) formatC(x, format = "f", digits = 3); fp <- function(p) ifelse(is.na(p), "", formatC(p, format = "g", digits = 2)); fn <- function(n) format(n, big.mark = ",", trim = TRUE)
md <- c("# Figure 2 (cross-sectional): results table", "",
  sprintf("Built %s by `analysis/F2h_bands.R` (rows 2-3) and `analysis/F2e_prepare.R` (row 1) on Expanse. Aggregate numbers only.", format(Sys.Date())),
  "Participant table `analysis_table_g2mh22q_unaffctl_2026-11-20.rds`: head-circumference carriers from Simons VIP, Cardiff, G2MH, G2MH22q (22q11.2 A-D), SSC and CHUSJ, SRS carriers from G2MH, Simons VIP, Simons Searchlight and SSC; non-carrier controls without autism (SSC siblings and parents, Simons VIP non-carriers). Effects are in SD of the outcome per SD of BMI. \"CNV x BMI\" is the carrier slope minus the control slope.", "",
  "## Row 1 (panels a-d). Head circumference, CNV x BMI, ages under 18", "",
  "Model: y ~ carrier + s(age, by carrier) + s(age, by BMI) + carrier x BMI (one genotype + controls). The plots show all ages; the test uses ages 2-17.", "",
  "| Genotype | Carriers | Controls | CNV x BMI | SE | P |", "|---|---|---|---|---|---|",
  r1[, sprintf("| %s | %s | %s | %s | %s | %s |", group, fn(n_carriers), fn(n_controls), f3(est), f3(se), fp(p))], "")
band_md <- function(oc, ttl, note) c(ttl, "", note, "",
  "| Genotype | Age band (y) | Carriers | Controls | Control slope (SE) | Carrier slope (SE) | CNV x BMI | SE | P | Heterogeneity across bands, P |", "|---|---|---|---|---|---|---|---|---|---|",
  BS[outcome == oc, sprintf("| %s | %s | %s | %s | %s (%s) | %s (%s) | %s | %s | %s | %s |", group, age_bin, fn(n_carriers), fn(n_controls), f3(slope_controls), f3(se_controls), f3(slope_carriers), f3(se_carriers),
     f3(diff), f3(se_diff), fp(p_diff), ifelse(seq_len(.N) == 1, sprintf("%s (Q = %s, df = %d)", fp(het_p), formatC(het_Q, format = "f", digits = 2), het_df), "")), by = .(group)]$V1, "")
md <- c(md, band_md("Head circumference", "## Row 2 (panel e). Head circumference, BMI effect by age band", "Model within each band: y ~ carrier x BMI + sex + age (one genotype + controls)."),
  band_md("SRS", "## Row 3 (panel f). Social Responsiveness (SRS composite score), BMI effect by age band",
          "SRS total, Box-Cox Z against SSC unaffected relatives of the same form (child or adult form). Controls: SSC unaffected siblings and parents. Model within each band: y ~ carrier cohort + BMI + carrier x BMI + sex + age."),
  "Bands with fewer than 15 carriers or 30 controls are omitted. Heterogeneity: Cochran's Q of the CNV x BMI estimates across the bands shown for that genotype.")
writeLines(md, file.path(WD, "Figure2_results_table.md")); cat("Figure2_results_table.md written\n")
