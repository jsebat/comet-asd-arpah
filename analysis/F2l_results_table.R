# COMET-ASD Figure 2 (cross-sectional): results table for rows 1-4 of the final layout (2026-11-21).  No new statistic: this script
# only assembles numbers already written by the analysis scripts into one Markdown table.
#   Row 1 (a-d): fig2_panel_abcd_cnv_x_bmi_under18.csv        (F2e_prepare.R)
#   Row 2 (e):   fig2_bands_by_genotype.csv, head circumference, with the heterogeneity test across bands (F2h_bands.R)
#   Rows 3-4 (f, g): SRS and SCQ per CNV, all ages: object R of cog_panels_boxcox_combined.RData
#                (cnv-growth-bmi 51b_cog_panels_boxcox_combined.R; the per-CNV panels of the Sacks BMI paper)
#   Also listed, not in the figure: SRS BMI effect by age band (F2h_bands.R).
#   # null model: none; this script computes no statistic.
# RUNS ON EXPANSE (light; login node) in comet_asd_arpah/fig2_bands3_2026-11-21.  Output: Figure2_results_table.md (aggregate).
suppressPackageStartupMessages(library(data.table))
U18 <- "/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_under18_2026-11-21"
LOCI <- c("16p11.2 del", "16p11.2 dup", "22q11.2 del", "22q11.2 dup")
r1 <- fread(file.path(U18, "fig2_panel_abcd_cnv_x_bmi_under18.csv")); BS <- fread("fig2_bands_by_genotype.csv")
e <- new.env(); load(file.path(U18, "cog_panels_boxcox_combined.RData"), e)
RC <- e$R[pheno %in% c("SRS", "SCQ") & group %in% LOCI & variant == "all carriers"]; nrel <- e$X[grp == "Unaffected relatives" & pheno %in% c("SRS", "SCQ"), .N, by = pheno]
f3 <- function(x) formatC(x, format = "f", digits = 3); fp <- function(p) ifelse(is.na(p), "", formatC(p, format = "g", digits = 2)); fn <- function(n) format(n, big.mark = ",", trim = TRUE)
band_md <- function(oc, ttl, note) c(ttl, "", note, "",
  "| Genotype | Age band (y) | Carriers | Controls | Control slope (SE) | Carrier slope (SE) | CNV x BMI | SE | P | Heterogeneity across bands, P |", "|---|---|---|---|---|---|---|---|---|---|",
  BS[outcome == oc, sprintf("| %s | %s | %s | %s | %s (%s) | %s (%s) | %s | %s | %s | %s |", group, age_bin, fn(n_carriers), fn(n_controls), f3(slope_controls), f3(se_controls), f3(slope_carriers), f3(se_carriers),
     f3(diff), f3(se_diff), fp(p_diff), ifelse(seq_len(.N) == 1, sprintf("%s (Q = %s, df = %d)", fp(het_p), formatC(het_Q, format = "f", digits = 2), het_df), "")), by = .(group)]$V1, "")
cog_md <- function(ph, ttl) c(ttl, "",
  sprintf("%s total, Box-Cox Z against SSC unaffected relatives, age-adjusted; all ages. Carriers from G2MH, Simons VIP, Simons Searchlight and SSC; reference: %s SSC unaffected relatives. Carrier slope: y ~ s(age) + BMI + cohort. CNV x BMI against the relatives: Box-Cox scale (y ~ carrier + s(age, by carrier) + s(age, by BMI) + carrier x BMI + cohort) and ordinal (cumulative-logit model of the raw total%s). The figure prints the slope and the ordinal P.",
          ph, fn(nrel[pheno == ph, N]), if (ph == "SRS") ", per SRS form, inverse-variance combined" else ""), "",
  "| Genotype | Carriers | Carrier slope | SE | CNV x BMI (Box-Cox) | SE | P (Box-Cox) | Ordinal log-odds | SE | P (ordinal) |", "|---|---|---|---|---|---|---|---|---|---|",
  RC[pheno == ph][match(LOCI, group), sprintf("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |", group, fn(n), f3(slope), f3(se), f3(diff), f3(diff_se), fp(diff_p), f3(ord_logodds), f3(ord_se), fp(ord_p))], "")
md <- c("# Figure 2 (cross-sectional): results table", "",
  sprintf("Built %s by `analysis/F2l_results_table.R` on Expanse from the outputs of `F2e_prepare.R` (row 1), `F2h_bands.R` (row 2) and cnv-growth-bmi `51b_cog_panels_boxcox_combined.R` (rows 3-4). Aggregate numbers only.", format(Sys.Date())),
  "Growth table `analysis_table_g2mh22q_unaffctl_2026-11-20.rds`: head-circumference carriers from Simons VIP, Cardiff, G2MH, G2MH22q (22q11.2 A-D), SSC and CHUSJ; non-carrier controls without autism (SSC siblings and parents, Simons VIP non-carriers). Effects are in SD of the outcome per SD of BMI. \"CNV x BMI\" is the carrier slope minus the control slope.", "",
  "## Row 1 (panels a-d). Head circumference, CNV x BMI, ages under 18", "",
  "Model: y ~ carrier + s(age, by carrier) + s(age, by BMI) + carrier x BMI (one genotype + controls). The plots show all ages; the test uses ages 2-17.", "",
  "| Genotype | Carriers | Controls | CNV x BMI | SE | P |", "|---|---|---|---|---|---|",
  r1[, sprintf("| %s | %s | %s | %s | %s | %s |", group, fn(n_carriers), fn(n_controls), f3(est), f3(se), fp(p))], "",
  band_md("Head circumference", "## Row 2 (panel e). Head circumference, BMI effect by age band", "Model within each band: y ~ carrier x BMI + sex + age (one genotype + controls). Bands with fewer than 15 carriers or 30 controls are omitted. Heterogeneity: Cochran's Q of the CNV x BMI estimates across the bands."),
  cog_md("SRS", "## Row 3 (panel f). Social Responsiveness Scale (SRS) against BMI, by CNV"),
  cog_md("SCQ", "## Row 4 (panel g). Social Communication Questionnaire (SCQ) against BMI, by CNV"),
  band_md("SRS", "## Not in the figure. SRS, BMI effect by age band", "Same band model as row 2, with a cohort-specific carrier term; controls: SSC unaffected siblings and parents."))
writeLines(md, "Figure2_results_table.md"); cat(md, sep = "\n")
