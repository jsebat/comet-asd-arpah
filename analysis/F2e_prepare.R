# COMET-ASD Figure 2 a-g, statistics restricted to ages under 18 (2026-11-21, Jon).  Replaces F2d_prepare.R as step 1 of 2.
# Why: 72% of the non-carrier controls are adults (mostly SSC parents) and 80% of the carriers are children.  The figure is about
# developmental trajectories, so the tests must not rest on a comparison of children with adults.  Changes from F2d_prepare.R:
#   1. panels a-d: the trajectory plots are unchanged (all ages); the CNV x BMI P value is refitted on ages < 18 only, with the
#      model of 17_main_with_ukbb.R: y ~ is_cnv + s(age, by = is_cnv) + s(age, by = BMI) + cnvBMI (one genotype + controls).
#   2. panels f-g (SRS): rows with age < 18 only; age adjustment (y_adj), slopes and the carrier-vs-control contrast refitted with
#      the functions of 24_cognition_bmi_slopes.R / 51b_cog_panels_boxcox_combined.R (copied below, unchanged).
# Panel e (BMI effect by age band, all four bands) is unchanged.  Participant table and controls as in F2d_prepare.R.
#   # null model: none; Wald tests of the model coefficients.
# RUNS ON EXPANSE in comet_asd_arpah/fig2_under18_2026-11-21 (inputs copied from fig2_unaffctl_2026-11-20).
# Output: compact_inputs.RData (participant-level points; stays on Expanse) and aggregate CSVs fig2_*.csv.
Sys.setenv(MAKE_BLOCKS = "0", VARIANT = "comet_fig2")
source("82_growth_blocks_v2.R")
GROUPS_K <- GROUPS; BLAB_K <- BLAB
notext <- function(p) { p$layers <- Filter(function(l) !inherits(l$geom, "GeomText"), p$layers); p }
pm_hc_all <- unique(bea[outcome == "Head circumference", .(group, est = est_main, se = se_main, p = p_main)])   # all ages (F2d), kept for comparison
cnvx18 <- function(G) { ctl <- dh[locus == "No CNV" & age < 18]; xc <- dh[locus == G & age < 18]
  x <- rbind(ctl, xc)[, is_cnv := factor(ifelse(locus == "No CNV", "No CNV", "CNV"), levels = c("No CNV", "CNV"))][, cnvBMI := as.numeric(is_cnv == "CNV") * BMI]
  c0 <- summary(bam(y ~ is_cnv + s(age, k = 15, by = is_cnv) + s(age, k = 10, by = BMI) + cnvBMI, data = x, method = "REML"))$p.table["cnvBMI", ]
  c1 <- summary(lm(y ~ is_cnv * BMI + sex + age, data = x))$coefficients["is_cnvCNV:BMI", ]   # check only: straight-line model
  data.table(group = G, est = unname(c0[1]), se = unname(c0[2]), p = unname(c0[4]), n_carriers = nrow(xc), n_controls = nrow(ctl), age_min = min(x$age), age_max = max(x$age), check_lm_est = unname(c1[1]), check_lm_p = unname(c1[4])) }
pm18 <- rbindlist(lapply(LOCI, cnvx18))
pm_hc <- rbind(pm_hc_all[group == "No CNV"], pm18[, .(group, est, se, p)])
tr <- lapply(GROUPS, function(G) notext(v2[[paste("HC", G)]] + labs(tag = NULL)))
ntr <- sapply(GROUPS, function(G) nrow(copy(dh[locus == G])[, grp := tail_of(BMI)][!is.na(grp)]))
bp <- pb[outcome == "Head circumference" & model == "locus-adjusted (primary)" & age_bin != "all ages"]
pall <- pb[outcome == "Head circumference" & age_bin == "all ages"]
nhc <- c(carriers = nrow(dh[locus %in% LOCI]), controls = nrow(dh[locus == "No CNV"]))
lv <- BLAB[BLAB %in% bp$age_bin]
fwrite(pm18, file.path(WD, "fig2_panel_abcd_cnv_x_bmi_under18.csv")); fwrite(pm_hc_all, file.path(WD, "fig2_panel_abcd_cnv_x_bmi_all_ages.csv")); fwrite(bp, file.path(WD, "fig2_panel_e_pooled_band_slopes.csv"))
fwrite(pall, file.path(WD, "fig2_pooled_all_ages.csv")); fwrite(data.table(group = names(ntr), n_in_panel = ntr), file.path(WD, "fig2_panel_n.csv"))
# SRS panels, ages < 18: functions slope() and vs_unaff() copied from 24_cognition_bmi_slopes.R
load(file.path(WD, "cog_panels_boxcox_combined.RData"))
LOCI_C <- LOCI; LOC <- LOCI; BR <- c(-Inf, -1, 0, 1, 2, Inf)
slope <- function(x, extra = "") { m <- gam(as.formula(paste("y ~ s(age, k = 8) + BMI", extra)), data = x, method = "REML"); co <- summary(m)$p.table["BMI", ]
  as.data.table(list(n = nrow(x), slope = unname(co[1]), se = unname(co[2]), p = unname(co[4]))) }
vs_unaff <- function(ctl, xc, extra = "") {
  z <- rbind(ctl, xc)[, is_cnv := factor(ifelse(grp == "Unaffected relatives", "ctl", "CNV"), levels = c("ctl", "CNV"))][, cnvBMI := as.numeric(is_cnv == "CNV") * BMI]
  m <- bam(as.formula(paste("y ~ is_cnv + s(age, k = 10, by = is_cnv) + s(age, k = 8, by = BMI) + cnvBMI", extra)), data = z, method = "fREML"); co <- summary(m)$p.table["cnvBMI", ]
  as.data.table(list(diff = unname(co[1]), diff_se = unname(co[2]), diff_p = unname(co[4]))) }
R_all <- copy(R); cat("
== SRS rows by group, all ages vs under 18
"); print(X[pheno == "SRS", .(all_ages = .N, under18 = sum(age < 18), form_child = sum(form2 == "child", na.rm = TRUE)), by = grp])
X <- X[pheno == "SRS" & age < 18]
X[, y_adj := { m <- gam(as.formula(paste("y ~ s(age, k = 8) + BMI", if (grp[1] %in% LOC && uniqueN(cohort) > 1) "+ factor(cohort)" else "")), data = .SD, method = "REML"); tt <- predict(m, type = "terms")
  y - tt[, "s(age)"] - (if ("factor(cohort)" %in% colnames(tt)) tt[, "factor(cohort)"] else 0) }, by = grp]
ctl <- X[grp == "Unaffected relatives"]; pr <- X[grp == "SSC ASD probands"]; x4 <- X[grp %in% LOC]; ex4 <- if (uniqueN(x4$cg) > 1) "+ cg" else ""
R <- rbind(cbind(data.table(pheno = "SRS", group = "Unaffected relatives", variant = "reference"), slope(ctl)),
           cbind(data.table(pheno = "SRS", group = "SSC ASD probands", variant = "reference"), slope(pr), vs_unaff(ctl, pr)),
           cbind(data.table(pheno = "SRS", group = "All CNVs", variant = "all carriers"), slope(x4, ex4), vs_unaff(ctl, x4, ex4)),
           rbindlist(lapply(LOC, function(g) { xc <- X[grp == g]; ex <- if (uniqueN(xc$cg) > 1) "+ cg" else ""; cbind(data.table(pheno = "SRS", group = g, variant = "all carriers"), slope(xc, ex), vs_unaff(ctl, xc, ex)) })), fill = TRUE)
fwrite(R, file.path(WD, "fig2_panel_fg_srs_under18.csv"))
fwrite(R_all[pheno == "SRS" & variant %in% c("reference", "all carriers"), .(pheno, group, variant, n, slope, se, p, diff, diff_se, diff_p)], file.path(WD, "fig2_panel_fg_srs_all_ages.csv"))
ph_ <- "SRS"; G <- names(REFC); x <- X[pheno == ph_ & grp %in% G]; yl <- ylim_of(ph_, FALSE)
fl <- rbindlist(lapply(G, function(g) cbind(grp = g, fitline(x[grp == g])))); bb <- rbindlist(lapply(G, function(g) cbind(grp = g, bins(x[grp == g]))))
ra <- R[pheno == ph_ & group == "All CNVs" & variant == "all carriers"]; pl <- pooled_line(ph_)
rs <- R[pheno == "SRS" & ((group %in% c("Unaffected relatives", "SSC ASD probands") & variant == "reference") | (group == "All CNVs" & variant == "all carriers"))]
GROUPS <- GROUPS_K
save(tr, ntr, GROUPS, pm_hc, bp, lv, x, fl, bb, ra, pl, rs, REFC, POOLC, XL, yl, BEACOLS, HCMAX, pfx, ptxt, file = file.path(WD, "compact_inputs.RData"))
cat("
== panels a-d, under 18
"); print(pm18); cat("
== panels a-d, all ages (F2d)
"); print(pm_hc_all)
cat("
== panel e (unchanged)
"); print(bp[, .(age_bin, n_carriers, n_controls, slope_controls, slope_carriers, diff, p_diff)])
cat("
== SRS under 18
"); print(R[, .(group, n, slope, se, p, diff, diff_se, diff_p)]); cat("
== SRS all ages (51b)
"); print(R_all[pheno == "SRS" & variant %in% c("reference", "all carriers"), .(group, n, slope, se, diff_p)])
cat("compact_inputs.RData written
")
