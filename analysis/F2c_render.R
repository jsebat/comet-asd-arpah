# COMET-ASD Figure 2, compact version, step 2 of 2: draw the discovery panels a-h at their printed size (4.65 x 4.15 in)
# from compact_inputs.RData (F2c_prepare.R).  Drawing only: every number printed is one already printed in
# F2_grant_figure_pvals.R.  2026-11-20 (Jon): largest text that fits; short panel titles; P values only (no slopes),
# keeping "CNV x BMI" so the reader knows what each test is.
#   # null model: none; Wald tests of the model coefficients (see F2_grant_figure_pvals.R).
# RUNS ON EXPANSE (light; login node) in comet_asd_arpah/fig2_compact_2026-11-20.  Output: fig2_discovery_compact.png
suppressPackageStartupMessages({ library(data.table); library(ggplot2); library(patchwork); library(mgcv) })
load("compact_inputs.RData")
FS <- 7; TS <- FS / 2.845; INK <- "#1b2a3a"
SM <- theme(plot.subtitle = element_text(face = "bold", size = FS, margin = margin(b = 1.5), colour = INK), plot.title = element_blank(),
            axis.title = element_text(size = FS), axis.title.x = element_text(margin = margin(t = 1)), axis.title.y = element_text(margin = margin(r = 1)),
            axis.text = element_text(size = FS - 0.8, colour = "grey25"), axis.ticks.length = unit(1.5, "pt"), axis.ticks = element_line(linewidth = 0.25), axis.line = element_line(linewidth = 0.3),
            legend.text = element_text(size = FS - 0.5), legend.key.size = unit(6, "pt"), legend.margin = margin(0, 0, 0, 0), legend.background = element_blank(), legend.spacing.x = unit(1, "pt"),
            plot.margin = margin(2, 3, 1, 2), plot.tag = element_text(size = FS + 2, face = "bold"), plot.tag.position = c(0.0, 1), plot.title.position = "plot")
pv <- function(p) gsub("= < ", "< ", sprintf("p = %s", pfx(p)), fixed = TRUE)
# ---- a-e: head circumference by age in the high and low BMI tails
short <- c("No CNV" = "Controls", "16p11.2 del" = "16p11.2 del", "16p11.2 dup" = "16p11.2 dup", "22q11.2 del" = "22q11.2 del", "22q11.2 dup" = "22q11.2 dup")
trp <- lapply(seq_along(GROUPS), function(i) { G <- GROUPS[i]; p <- tr[[i]]; ctl <- G == "No CNV"; pp <- pm_hc[group == G, p][1]
  for (j in seq_along(p$layers)) { if (inherits(p$layers[[j]]$geom, "GeomPoint")) { p$layers[[j]]$aes_params$size <- if (ctl) 0.08 else 0.45; p$layers[[j]]$aes_params$stroke <- 0.2 }
    if (inherits(p$layers[[j]]$geom, "GeomSmooth")) p$layers[[j]]$aes_params$linewidth <- 0.6
    if (inherits(p$layers[[j]]$geom, "GeomHline")) p$layers[[j]]$aes_params$linewidth <- 0.25 }
  p <- p + annotate("text", x = HCMAX, y = -3.5, hjust = 1, vjust = 0, size = TS, lineheight = 0.85, fontface = if (isTRUE(pp < 0.05)) "bold" else "plain",
                    label = if (ctl) paste0("BMI ", pv(pp)) else paste0("CNV × BMI\n", pv(pp))) +
    scale_x_continuous(breaks = c(10, 30, 50)) + scale_y_continuous(breaks = c(-2, 0, 2)) +
    annotate("text", x = HCMAX, y = 3.55, hjust = 1, vjust = 1, size = TS, label = sprintf("n = %s", format(ntr[[G]], big.mark = ","))) +
    labs(subtitle = sprintf("%s  %s", letters[i - 1], short[G]), x = "Age (years)", y = if (i == 2) "Head circumference (SD)" else NULL, title = NULL) +
    theme_classic(base_size = FS) + SM + theme(legend.position = "none")
  if (i != 2) p <- p + theme(axis.text.y = element_blank())
  p })
# colour key once, in the control panel (colours as drawn by the pipeline: high BMI red, low BMI teal)
cols <- tryCatch(tr[[1]]$scales$get_scales("colour")$palette(2), error = function(e) c("#F8766D", "#00BFC4"))
trp[[2]] <- trp[[2]] + annotate("text", x = HCMAX, y = 2.7, label = "high BMI", hjust = 1, vjust = 1, size = TS, colour = "#D9544D", fontface = "bold") +
  annotate("text", x = HCMAX, y = 1.9, label = "low BMI", hjust = 1, vjust = 1, size = TS, colour = "#1A9BA1", fontface = "bold")
# ---- f: BMI effect on head circumference by age band, carriers pooled vs controls (bars + CNV x BMI P)
long <- rbind(bp[, .(age_bin, who = "Controls", slope = slope_controls, se = se_controls)], bp[, .(age_bin, who = "CNV carriers", slope = slope_carriers, se = se_carriers)])
long[, `:=`(who = factor(who, c("Controls", "CNV carriers")), age_bin = factor(age_bin, lv))]
dg <- position_dodge(width = 0.8)
plf <- bp[, .(age_bin = factor(age_bin, lv), y = pmax(slope_controls + 1.96 * se_controls, slope_carriers + 1.96 * se_carriers) + 0.03, lab = sapply(p_diff, pfx), face = ifelse(p_diff < 0.05, "bold", "plain"))]
ytop <- max(plf$y) + 0.34
pf <- ggplot(long, aes(age_bin, slope, fill = who)) + geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.25) + geom_col(position = dg, width = 0.75) +
  geom_errorbar(aes(ymin = slope - 1.96 * se, ymax = slope + 1.96 * se), position = dg, width = 0.25, linewidth = 0.3, colour = "grey20") +
  geom_text(data = plf, aes(age_bin, y, label = lab, fontface = face), inherit.aes = FALSE, angle = 90, hjust = 0, vjust = 0.5, size = TS) +
  annotate("text", x = 4.45, y = ytop, label = "CNV × BMI p", hjust = 1, vjust = 1, size = TS) +
  scale_fill_manual(values = c("Controls" = "#8C9A9A", "CNV carriers" = "#4B6EA9"), labels = c("Controls", "Carriers")) + scale_x_discrete(labels = c("2-9", "10-18", "19-39", "40+")) + coord_cartesian(ylim = c(min(0, min(long$slope - 1.96 * long$se)), ytop)) +
  labs(x = "Age (years)", y = "Head circ. per SD of BMI", fill = NULL, subtitle = "e  BMI effect by age") + theme_classic(base_size = FS) + SM +
  theme(legend.position = "bottom", legend.direction = "horizontal", legend.box.spacing = unit(0, "pt"), axis.text.x = element_text(size = FS - 1.6))
# ---- g: SRS against BMI (controls, autism without a CNV, four CNVs pooled)
labp <- gsub("= < ", "< ", sprintf("CNV × BMI\np = %s", ptxt(ra$diff_p)), fixed = TRUE)
XR <- XL[2] + 5.4   # right edge of panel f: room for the group labels beside the data
pg <- ggplot(x, aes(BMI, y_adj, colour = grp)) + geom_hline(yintercept = 0, linetype = 2, colour = "grey40", linewidth = 0.25) +
  geom_point(size = 0.3, alpha = 0.35, stroke = 0) + geom_ribbon(data = fl, aes(BMI, fit, ymin = fit - 1.96 * se.fit, ymax = fit + 1.96 * se.fit, fill = grp), alpha = 0.25, colour = NA) +
  geom_line(data = fl, aes(BMI, fit), linewidth = 0.6) + geom_line(data = pl, aes(BMI, fit), inherit.aes = FALSE, colour = POOLC, linewidth = 0.9) +
  annotate("text", x = XR, y = yl[2], label = labp, hjust = 1, vjust = 1, size = TS, lineheight = 0.85, colour = POOLC, fontface = if (isTRUE(ra$diff_p < 0.05)) "bold" else "plain") +
  annotate("text", x = XL[2] + 0.25, y = 3.2, label = "Autism,\nno CNV", hjust = 0, vjust = 0.5, size = TS, lineheight = 0.85, colour = "#1a1a1a", fontface = "bold") +
  annotate("text", x = XL[2] + 0.25, y = -0.5, label = "Controls", hjust = 0, vjust = 0.5, size = TS * 0.92, colour = "#6f7d7d", fontface = "bold") +
  annotate("text", x = XL[2] + 0.25, y = 2.2, label = "CNV\ncarriers", hjust = 0, vjust = 0.5, size = TS, lineheight = 0.85, colour = POOLC, fontface = "bold") +
  scale_colour_manual(values = REFC, guide = "none") + scale_fill_manual(values = REFC, guide = "none") + scale_x_continuous(breaks = c(-2, 0, 2, 4)) + coord_cartesian(xlim = c(XL[1], XR), ylim = yl) +
  labs(x = "BMI (Z)", y = "SRS (Z)", subtitle = "f  SRS vs BMI") + theme_classic(base_size = FS) + SM
# ---- h: BMI slope on SRS
rs <- copy(rs); rs[, lab := factor(c("Unaffected relatives" = "Controls", "SSC ASD probands" = "Autism\nno CNV", "All CNVs" = "4 CNVs")[group], c("Controls", "Autism\nno CNV", "4 CNVs"))]
rs[, col := c("Unaffected relatives" = "#8C9A9A", "SSC ASD probands" = "#1a1a1a", "All CNVs" = POOLC)[group]]
rs[, ptx := ifelse(is.na(diff_p), "", gsub("= < ", "< ", sprintf("p = %s", pfx(diff_p)), fixed = TRUE))]
ph <- ggplot(rs, aes(lab, slope, fill = col)) + geom_hline(yintercept = 0, colour = "grey40", linewidth = 0.25) + geom_col(width = 0.65) +
  geom_errorbar(aes(ymin = slope - 1.96 * se, ymax = slope + 1.96 * se), width = 0.2, linewidth = 0.3, colour = "grey20") +
  geom_text(aes(y = slope + 1.96 * se + 0.008, label = ptx, fontface = ifelse(!is.na(diff_p) & diff_p < 0.05, "bold", "plain")), size = TS, vjust = 0) +
  scale_fill_identity() + coord_cartesian(ylim = c(min(-0.02, min(rs$slope - 1.96 * rs$se) - 0.005), max(rs$slope + 1.96 * rs$se) + 0.035)) +
  labs(x = NULL, y = "SRS per SD of BMI", subtitle = "g  BMI effect on SRS") + theme_classic(base_size = FS) + SM + theme(axis.text.x = element_text(size = FS - 2, lineheight = 0.85, colour = INK)) + scale_x_discrete(expand = expansion(add = c(0.6, 0.95)))
# ---- layout: a b c f / d e g h, under the "Discovery" header
P <- c(trp, list(pf, pg, ph))   # panel letters are in the titles
hdr <- ggplot() + annotate("text", x = 0.5, y = 0.62, label = "Gene × BMI interactions influence developmental trajectories", size = (FS + 1.5) / 2.845, fontface = "bold", colour = INK) +
  annotate("segment", x = 0.01, xend = 0.99, y = 0.08, yend = 0.08, colour = INK, linewidth = 0.5) + xlim(0, 1) + ylim(0, 1) + theme_void() + theme(plot.margin = margin(0, 0, 2, 0))
body <- wrap_plots(trp[2:5], nrow = 1, widths = c(1.12, 1, 1, 1)) / wrap_plots(list(pf, pg, ph), nrow = 1, widths = c(1.15, 1, 1.1))   # the control panel (trp[[1]]) is not shown
fig <- hdr / body + plot_layout(heights = c(0.055, 1))
ggsave("fig2_discovery_compact.png", fig, width = 4.65, height = 4.15, dpi = 500, bg = "white")
cat("fig2_discovery_compact.png written\n")
