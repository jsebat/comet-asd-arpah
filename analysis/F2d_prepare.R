# COMET-ASD Figure 2 a-g, corrected controls (2026-11-20).  Replaces F2c_prepare.R as step 1 of 2; F2c_render.R (drawing) is unchanged.
# Why: the Sacks BMI-paper session found that the child "non-carrier controls" of analysis_table_g2mh22q_2026-11-19.rds were the SSC
# autistic probands, and that the pooled "four CNVs" band model (panel e) had no CNV term.  This script changes those two things only:
#   1. participant table = analysis_table_g2mh22q_unaffctl_2026-11-20.rds (controls: SSC designated siblings, SSC parents, Simons VIP
#      non-carriers without autism), run through the frozen 82_growth_blocks_v2.R of cnv-growth-bmi (commit 5c6229e), which keeps
#      the five analysis groups and then sources 38_fig6_numbers.R -> 17_main_with_ukbb.R (statistics of 17 unchanged);
#   2. panel e = pooled band slopes of 82, "locus-adjusted (primary)": y ~ locus (controls = reference) + BMI + CNV x BMI + sex + age.
# Panels a-d: per-genotype CNV x BMI, all ages (bea$p_main of 17), as before.  Panels f-g (SRS): unchanged inputs (unaffected relatives).
#   # null model: none; Wald tests of the model coefficients (17 and 82).
# RUNS ON EXPANSE in comet_asd_arpah/fig2_unaffctl_2026-11-20 (frozen inputs copied from
# growth_tables_20260920/main_with_ukbb/v11_unaffected_controls_2026-11-20/main; SRS inputs from fig2_compact_2026-11-20).
# Output: compact_inputs.RData (participant-level points; stays on Expanse) and aggregate CSVs fig2_*.csv.
Sys.setenv(MAKE_BLOCKS = "0", VARIANT = "comet_fig2")
source("82_growth_blocks_v2.R")
GROUPS_K <- GROUPS; BLAB_K <- BLAB
notext <- function(p) { p$layers <- Filter(function(l) !inherits(l$geom, "GeomText"), p$layers); p }
pm_hc <- unique(bea[outcome == "Head circumference", .(group, est = est_main, se = se_main, p = p_main)])
tr <- lapply(GROUPS, function(G) notext(v2[[paste("HC", G)]] + labs(tag = NULL)))
ntr <- sapply(GROUPS, function(G) nrow(copy(dh[locus == G])[, grp := tail_of(BMI)][!is.na(grp)]))
bp <- pb[outcome == "Head circumference" & model == "locus-adjusted (primary)" & age_bin != "all ages"]
pall <- pb[outcome == "Head circumference" & age_bin == "all ages"]
nhc <- c(carriers = nrow(dh[locus %in% LOCI]), controls = nrow(dh[locus == "No CNV"]))
lv <- BLAB[BLAB %in% bp$age_bin]
fwrite(pm_hc, file.path(WD, "fig2_panel_abcd_cnv_x_bmi.csv")); fwrite(bp, file.path(WD, "fig2_panel_e_pooled_band_slopes.csv"))
fwrite(pall, file.path(WD, "fig2_pooled_all_ages.csv")); fwrite(data.table(group = names(ntr), n_in_panel = ntr), file.path(WD, "fig2_panel_n.csv"))
# SRS panels: same objects as F2c_prepare.R
load(file.path(WD, "cog_panels_boxcox_combined.RData"))
LOCI_C <- LOCI; LOC <- LOCI; BR <- c(-Inf, -1, 0, 1, 2, Inf)
ph_ <- "SRS"; G <- names(REFC); x <- X[pheno == ph_ & grp %in% G]; yl <- ylim_of(ph_, FALSE)
fl <- rbindlist(lapply(G, function(g) cbind(grp = g, fitline(x[grp == g])))); bb <- rbindlist(lapply(G, function(g) cbind(grp = g, bins(x[grp == g]))))
ra <- R[pheno == ph_ & group == "All CNVs" & variant == "all carriers"]; pl <- pooled_line(ph_)
rs <- R[pheno == "SRS" & ((group %in% c("Unaffected relatives", "SSC ASD probands") & variant == "reference") | (group == "All CNVs" & variant == "all carriers"))]
GROUPS <- GROUPS_K
save(tr, ntr, GROUPS, pm_hc, bp, lv, x, fl, bb, ra, pl, rs, REFC, POOLC, XL, yl, BEACOLS, HCMAX, pfx, ptxt, file = file.path(WD, "compact_inputs.RData"))
cat("\n== panels a-d\n"); print(pm_hc); cat("\n== panel e\n"); print(bp[, .(age_bin, n_carriers, n_controls, slope_controls, slope_carriers, diff, p_diff, p_diff_family_clustered, het_p)])
cat("\n== pooled all ages\n"); print(pall[, .(model, n_carriers, n_controls, diff, se_diff, p_diff)]); print(nhc); print(ntr)
cat("\n== SRS\n"); print(rs[, .(group, n, slope, se, diff_p)])
cat("compact_inputs.RData written\n")
