# COMET-ASD Figure 2, cross-sectional half, three rows (2026-11-21, Jon).  Drawing only.
#   Column titles: the four genotypes (they apply to every row).
#   Row 1 (a-d): head circumference by age in the high and low BMI tails (as F2c_render.R); the CNV x BMI P value is the
#                under-18 fit of F2e_prepare.R.
#   Row 2 (e):   head circumference, BMI effect by age band (2-9, 10-18, 19+), carriers of one genotype against controls.
#   Rows 3-4 (f, g): SRS and SCQ against BMI, all ages, one panel per genotype: the per-CNV panels of the Sacks BMI paper
#                (Jon, 2026-11-21, relayed by the Sacks session), with the ordinal CNV x BMI P value only.
#   Row 2 is read from fig2_bands_by_genotype.csv (F2h_bands.R: models, band rule and heterogeneity test are described there).
#   Tried and dropped the same day: SRS and SCQ age-band rows, a fourth age band (40-73), an under-18 SRS scatter (F2i_srs_points.R).
#   # null model: none; this script computes no statistic.
# RUNS ON EXPANSE (light; login node) in comet_asd_arpah/fig2_bands3_2026-11-21; reads compact_inputs.RData from
# fig2_under18_2026-11-21.  Output: fig2_crosssec_3row.png
suppressPackageStartupMessages({ library(data.table); library(ggplot2); library(patchwork); library(mgcv) })
IN <- "/expanse/projects/sebat1/jsebat/comet_asd_arpah/fig2_under18_2026-11-21"
load(file.path(IN, "compact_inputs.RData"))                       # tr, ntr, GROUPS, pm_hc (under 18), pfx, HCMAX
LOCI <- c("16p11.2 del", "16p11.2 dup", "22q11.2 del", "22q11.2 dup")
BLAB <- c("2-9", "10-18", "19+")
BS <- fread("fig2_bands_by_genotype.csv")
# ---- drawing
FS <- 7; TS <- FS / 2.845; INK <- "#1b2a3a"
SM <- theme(plot.subtitle = element_text(face = "bold", size = FS, margin = margin(b = 1.5), colour = INK), plot.title = element_blank(),
            axis.title = element_text(size = FS), axis.title.x = element_text(margin = margin(t = 1)), axis.title.y = element_text(margin = margin(r = 1)),
            axis.text = element_text(size = FS - 0.8, colour = "grey25"), axis.ticks.length = unit(1.5, "pt"), axis.ticks = element_line(linewidth = 0.25), axis.line = element_line(linewidth = 0.3),
            legend.text = element_text(size = FS - 0.5), legend.key.size = unit(6, "pt"), legend.margin = margin(0, 0, 0, 0), legend.background = element_blank(), legend.spacing.x = unit(1, "pt"),
            plot.margin = margin(2, 3, 1, 2), plot.title.position = "plot")
pv <- function(p) gsub("= < ", "< ", sprintf("p = %s", pfx(p)), fixed = TRUE)
# row 1: trajectories (drawing code of F2c_render.R)
trp <- lapply(2:5, function(i) { G <- GROUPS[i]; p <- tr[[i]]; pp <- pm_hc[group == G, p][1]
  for (j in seq_along(p$layers)) { if (inherits(p$layers[[j]]$geom, "GeomPoint")) { p$layers[[j]]$aes_params$size <- 0.45; p$layers[[j]]$aes_params$stroke <- 0.2 }
    if (inherits(p$layers[[j]]$geom, "GeomSmooth")) p$layers[[j]]$aes_params$linewidth <- 0.6
    if (inherits(p$layers[[j]]$geom, "GeomHline")) p$layers[[j]]$aes_params$linewidth <- 0.25 }
  p <- p + annotate("text", x = HCMAX, y = -3.5, hjust = 1, vjust = 0, size = TS, lineheight = 0.85, fontface = if (isTRUE(pp < 0.05)) "bold" else "plain", label = paste0("CNV × BMI\n", pv(pp))) +
    scale_x_continuous(breaks = c(10, 30, 50)) + scale_y_continuous(breaks = c(-2, 0, 2)) +
    annotate("text", x = HCMAX, y = 3.55, hjust = 1, vjust = 1, size = TS, label = sprintf("n = %s", format(ntr[[G]], big.mark = ","))) +
    annotate("text", x = -Inf, y = Inf, label = letters[i - 1], hjust = -0.6, vjust = 1.25, size = (FS + 1) / 2.845, fontface = "bold", colour = INK) +
    labs(title = G, subtitle = NULL, x = "Age (years)", y = if (i == 2) "Head circumference (SD)" else NULL) +   # genotype = column title, centred over the panel
    theme_classic(base_size = FS) + SM + theme(legend.position = "none", plot.title.position = "panel", plot.title = element_text(face = "bold", size = FS + 1.5, hjust = 0.5, colour = INK, margin = margin(b = 2)))
  if (i != 2) p <- p + theme(axis.text.y = element_blank())
  p })
trp[[1]] <- trp[[1]] + annotate("text", x = HCMAX, y = 2.7, label = "high BMI", hjust = 1, vjust = 1, size = TS, colour = "#D9544D", fontface = "bold") +
  annotate("text", x = HCMAX, y = 1.9, label = "low BMI", hjust = 1, vjust = 1, size = TS, colour = "#1A9BA1", fontface = "bold")
# rows 2-3: bars per age band, one panel per genotype; common y range within a row
plab <- function(p) ifelse(p < 0.001, sub("e-0", "e-", formatC(p, format = "e", digits = 0), fixed = TRUE), sapply(p, pfx))   # short form below 0.001 (9e-5)
dg <- position_dodge(width = 0.8); XLAB <- BLAB
bandrow <- function(oc, last) { d <- BS[outcome == oc]
  lo <- min(0, d$slope_controls - 1.96 * d$se_controls, d$slope_carriers - 1.96 * d$se_carriers); hi <- max(d$slope_controls + 1.96 * d$se_controls, d$slope_carriers + 1.96 * d$se_carriers)
  # top of the axis: just enough room for the tallest rotated P label (about 6.5% of the axis height per character)
  d[, lab := plab(p_diff)][, ylab := pmax(slope_controls + 1.96 * se_controls, slope_carriers + 1.96 * se_carriers) + 0.03 * (hi - lo)]
  top <- max(hi, d[, max((ylab - 0.065 * nchar(lab) * lo) / (1 - 0.065 * nchar(lab)))])
  lapply(seq_along(LOCI), function(i) { g <- d[group == LOCI[i]]
    long <- rbind(g[, .(age_bin, who = "Controls", slope = slope_controls, se = se_controls)], g[, .(age_bin, who = "Carriers", slope = slope_carriers, se = se_carriers)])
    long[, `:=`(who = factor(who, c("Controls", "Carriers")), age_bin = factor(age_bin, BLAB))]
    pl <- g[, .(age_bin = factor(age_bin, BLAB), y = pmax(slope_controls + 1.96 * se_controls, slope_carriers + 1.96 * se_carriers) + 0.03 * (hi - lo), lab = plab(p_diff), face = ifelse(p_diff < 0.05, "bold", "plain"))]
    p <- ggplot(long, aes(age_bin, slope, fill = who)) + geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.25) + geom_col(position = dg, width = 0.75) +
      geom_errorbar(aes(ymin = slope - 1.96 * se, ymax = slope + 1.96 * se), position = dg, width = 0.25, linewidth = 0.3, colour = "grey20") +
      geom_text(data = pl, aes(age_bin, y, label = lab, fontface = face), inherit.aes = FALSE, angle = 90, hjust = 0, vjust = 0.5, size = TS) +
      scale_fill_manual(values = c("Controls" = "#8C9A9A", "Carriers" = "#4B6EA9"), drop = FALSE) + scale_x_discrete(labels = XLAB, drop = FALSE) + coord_cartesian(ylim = c(lo, top)) +
      labs(x = if (last) "Age (years)" else NULL, y = if (i == 1) "SD per SD of BMI" else NULL, fill = NULL) + theme_classic(base_size = FS) + SM + theme(axis.text.x = element_text(size = FS - 1.2))
    if (i != 1) p <- p + theme(axis.text.y = element_blank())
    p }) }
# rows 3-4: SRS and SCQ against BMI, one panel per genotype, ALL AGES: the per-CNV panels of the Sacks BMI paper (v2 Fig. 2 k-n and
# p-s; cnv-growth-bmi 51b_cog_panels_boxcox_combined.R / 84_v2_block_srs_scq.R), redrawn here at the printed size from the same
# objects (X, R, fitline, bins of cog_panels_boxcox_combined.RData).  Points = carriers coloured by BMI tail; black line and band =
# carrier fit; diamonds = binned means; dashed grey line = SSC unaffected relatives.  Printed: carrier slope (R$slope, Box-Cox Z per SD of
# BMI) and the ORDINAL CNV x BMI P against those relatives (R$ord_p: cumulative-logit model of the raw total, combined across SRS
# forms; Jon: "include only the ordinal p-values").  No statistic is computed here.
load(file.path(IN, "cog_panels_boxcox_combined.RData")); LOC <- LOCI; BR <- c(-Inf, -1, 0, 1, 2, Inf)
print(R[pheno %in% c("SRS", "SCQ") & group %in% LOCI & variant == "all carriers", .(pheno, group, n, slope = round(slope, 3), diff_p = signif(diff_p, 3), ord_p = signif(ord_p, 3))]); print(COLS3)
cogrow <- function(ph) { yl <- ylim_of(ph, TRUE); d0 <- diff(yl); yl <- yl + c(-0.2, 0.16) * d0; fu <- fitline(X[pheno == ph & grp == "Unaffected relatives"])
  lapply(seq_along(LOCI), function(i) { g <- LOCI[i]; x <- X[pheno == ph & grp == g]; x[, tail3 := factor(tail3, names(COLS3))]; fl <- fitline(x); bb <- bins(x); r <- R[pheno == ph & group == g & variant == "all carriers"]
    p <- ggplot(x, aes(BMI, y_adj)) + geom_hline(yintercept = 0, linetype = 2, colour = "grey40", linewidth = 0.25) +
      geom_line(data = fu, aes(BMI, fit), colour = REFC[["Unaffected relatives"]], linetype = 2, linewidth = 0.5) +
      geom_point(aes(colour = tail3), size = 0.5, alpha = 0.7, stroke = 0) +
      geom_ribbon(data = fl, aes(BMI, fit, ymin = fit - 1.96 * se.fit, ymax = fit + 1.96 * se.fit), fill = "grey30", alpha = 0.18) + geom_line(data = fl, aes(BMI, fit), colour = "grey10", linewidth = 0.6) +
      geom_pointrange(data = bb, aes(bmi, m, ymin = m - se, ymax = m + se), colour = "grey10", size = 0.15, linewidth = 0.35, shape = 18) +
      annotate("text", x = XL[2], y = yl[2], label = paste0("CNV × BMI
", pv(r$ord_p)), hjust = 1, vjust = 1, size = TS, lineheight = 0.85, fontface = if (isTRUE(r$ord_p < 0.05)) "bold" else "plain") +
      annotate("text", x = XL[2], y = yl[1], label = sprintf("n = %s
slope %+.2f", format(nrow(x), big.mark = ","), r$slope), hjust = 1, vjust = -0.15, size = TS, lineheight = 0.85) +
      scale_colour_manual(values = COLS3, drop = FALSE, guide = "none") + scale_x_continuous(breaks = c(-2, 0, 2, 4)) + coord_cartesian(xlim = XL, ylim = yl) +
      labs(x = "BMI (Z)", y = if (i == 1) paste(ph, "(Z)") else NULL) + theme_classic(base_size = FS) + SM
    # no colour key here: red = high BMI and teal = low BMI as in row 1, grey = 30th-70th centile (legend text)
    if (i != 1) p <- p + theme(axis.text.y = element_blank())
    p }) }
rowhdr <- function(s) wrap_elements(full = ggplot() + annotate("text", x = 0, y = 0.5, label = s, hjust = 0, size = TS, fontface = "bold", colour = INK) + xlim(0, 1) + ylim(0, 1) + theme_void() + theme(plot.margin = margin(3, 0, 0, 2)))
W <- c(1.12, 1, 1, 1)
bandblock <- function(oc, last = FALSE) wrap_plots(bandrow(oc, last), nrow = 1, widths = W, guides = "collect") & theme(legend.position = if (last) "bottom" else "none", legend.direction = "horizontal", legend.box.spacing = unit(0, "pt"))
hdr <- wrap_elements(full = ggplot() + annotate("text", x = 0.5, y = 0.58, label = "Gene × BMI interactions shift developmental\ntrajectories and autistic traits", size = (FS + 1.5) / 2.845, fontface = "bold", colour = INK, lineheight = 0.95) +
  annotate("segment", x = 0.01, xend = 0.99, y = 0.08, yend = 0.08, colour = INK, linewidth = 0.5) + xlim(0, 1) + ylim(0, 1) + theme_void() + theme(plot.margin = margin(0, 0, 2, 0)))
fig <- hdr / wrap_plots(trp, nrow = 1, widths = W) /
  rowhdr("e  Head circumference: BMI effect by age band (number = CNV × BMI p)") / bandblock("Head circumference", TRUE) /
  rowhdr("f  Social Responsiveness (SRS composite score) vs BMI") / wrap_plots(cogrow("SRS"), nrow = 1, widths = W) /
  rowhdr("g  Social Communication Questionnaire (SCQ) vs BMI") / wrap_plots(cogrow("SCQ"), nrow = 1, widths = W) +
  plot_layout(heights = c(0.33, 1.55, 0.13, 1.22, 0.13, 1.3, 0.13, 1.3))
ggsave("fig2_crosssec_3row.png", fig, width = 4.65, height = 6.9, dpi = 500, bg = "white")
cat("fig2_crosssec_3row.png written\n")
