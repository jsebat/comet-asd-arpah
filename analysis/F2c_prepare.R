# COMET-ASD Figure 2, compact version (2026-11-20, Jon: shrink the figure, text as large as possible, short panel titles,
# P values only).  Step 1 of 2: compute the panel inputs with the cnv-growth-bmi pipeline (same models and numbers as
# F2_grant_figure_pvals.R) and save them for F2c_render.R, which only draws.  No new statistics.
#   # null model: none; Wald tests of the model coefficients, as in F2_grant_figure_pvals.R.
# RUNS ON EXPANSE in comet_asd_arpah/fig2_compact_2026-11-20 (inputs copied from fig2_cnvxbmi_pvals_2026-11-19).
# Output (stays on Expanse; holds participant-level points): compact_inputs.RData
source("17_main_with_ukbb.R")
load(file.path(WD, "cog_panels_boxcox_combined.RData"))
LOCI_C <- LOCI; LOC <- LOCI; BR <- c(-Inf, -1, 0, 1, 2, Inf)
notext <- function(p) { p$layers <- Filter(function(l) !inherits(l$geom, "GeomText"), p$layers); p }
pm_hc <- unique(bea[outcome == "Head circumference", .(group, est = est_main, se = se_main, p = p_main)])
tr <- lapply(GROUPS, function(G) notext(v2[[paste("HC", G)]] + labs(tag = NULL)))
ntr <- sapply(GROUPS, function(G) nrow(copy(dh[locus == G])[, grp := tail_of(BMI)][!is.na(grp)]))
bp <- band_slopes(dh[locus %in% LOCI], dh[locus == "No CNV"])
lv <- BLAB[BLAB %in% bp$age_bin]
ph_ <- "SRS"; G <- names(REFC); x <- X[pheno == ph_ & grp %in% G]; yl <- ylim_of(ph_, FALSE)
fl <- rbindlist(lapply(G, function(g) cbind(grp = g, fitline(x[grp == g])))); bb <- rbindlist(lapply(G, function(g) cbind(grp = g, bins(x[grp == g]))))
ra <- R[pheno == ph_ & group == "All CNVs" & variant == "all carriers"]; pl <- pooled_line(ph_)
rs <- R[pheno == "SRS" & ((group %in% c("Unaffected relatives", "SSC ASD probands") & variant == "reference") | (group == "All CNVs" & variant == "all carriers"))]
save(tr, ntr, GROUPS, pm_hc, bp, lv, x, fl, bb, ra, pl, rs, REFC, POOLC, XL, yl, BEACOLS, HCMAX, pfx, ptxt, file = file.path(WD, "compact_inputs.RData"))
print(pm_hc); print(bp); print(rs[, .(group, n, slope, se, diff_p)]); print(ntr)
cat("compact_inputs.RData written\n")
