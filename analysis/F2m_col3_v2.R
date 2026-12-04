# COMET-ASD Figure 2, longitudinal column (panels h-j), drawn at its printed size (2.55 x 4.15 in), from the Sacks BMI-paper
# rebuild of the same analysis (cnv-growth-bmi 80_longitudinal_v2.R, run_v2_2026-11-20/longitudinal; Jon 2026-11-21: "switch").
# Why: my build (A1 -> A4 -> A7) scored BMI with childsds and switched from WHO 2006 to WHO 2007 at age 5.00, but WHO 2007 starts at
# 61 months, so every visit aged 5.00-5.08 had no BMI Z and was dropped (15 Simons VIP, 11 G2MH22q visits); it also dropped head
# measurements of girls aged 17-18 (UK90 ends at 17 for girls).  The v2 build scores with 00_scoring.R and pools genotypes with one
# intercept per cohort within genotype.  Drawing is that of F2c_col3.R; the points, lines and P values are the v2 ones:
#   intervals = IC, partial residuals and slope/P per panel = PRC (both in DATA/longitudinal_v2_panels.rds, participant level),
#   heterogeneity P = results_head_circumference.csv.  No statistic is computed here.
#   # null model: none; Wald (Satterthwaite) test of the BMI coefficient in each mixed model (80_longitudinal_v2.R).
# Output: figures/COMET_ASD_Figure2_col3.png, then joined to panels a-g by F2_compose_v2.py.
suppressPackageStartupMessages({ library(data.table); library(ggplot2); library(patchwork); library(lmerTest); library(splines) })
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
SK <- readRDS("C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/CNV_growth_trajectories_data/longitudinal_v2_panels.rds"); I <- as.data.table(SK$IC)
PR <- as.data.table(SK$PRC)[, panel := ifelse(panel == "All four CNVs", "All carriers", as.character(panel))]
cat("v2 panels built", format(SK$built), "| children", uniqueN(I$id), "| pairs", nrow(I), "\n")
INK <- "#1b2a3a"; MUTE <- "#6b7785"; GRID <- "#e6eaee"; FS <- 7; TS <- FS / 2.845
GL <- c("16p11.2 del", "16p11.2 dup", "22q11.2 del", "22q11.2 dup")
GENO5 <- c("16p11.2 del" = "#0072B2", "16p11.2 dup" = "#E69F00", "22q11.2 del" = "#009E73", "22q11.2 dup" = "#CC79A7", "All carriers" = INK)
th <- theme_minimal(base_size = FS) + theme(panel.grid.minor = element_blank(), panel.grid.major = element_line(colour = GRID, linewidth = 0.25),
        axis.title = element_text(colour = INK, size = FS), axis.text = element_text(colour = "grey25", size = FS - 0.8), legend.position = "none",
        plot.subtitle = element_text(face = "bold", size = FS, colour = INK, margin = margin(b = 1.5)), plot.title.position = "plot",
        plot.tag = element_text(size = FS + 2, face = "bold"), plot.tag.position = c(0, 1), plot.margin = margin(2, 2, 1, 2),
        axis.title.x = element_text(margin = margin(t = 1)), axis.title.y = element_text(margin = margin(r = 1)))
# i: the design in one line
pI <- ggplot() + xlim(0, 100) + ylim(0, 10) +
  annotate("text", x = 0, y = 8.6, label = "h", size = TS, fontface = "bold", colour = INK, hjust = 0) +
  annotate("rect", xmin = 6, xmax = 42, ymin = 0.5, ymax = 9.5, fill = "#e6f0fb", colour = "#24599c", linewidth = 0.35) +
  annotate("text", x = 24, y = 5, label = "BMI\nat a visit", size = TS, fontface = "bold", colour = INK, lineheight = 0.85) +
  annotate("segment", x = 44, xend = 54, y = 5, yend = 5, colour = INK, linewidth = 0.5, arrow = arrow(length = unit(0.05, "in"), type = "closed")) +
  annotate("rect", xmin = 56, xmax = 99, ymin = 0.5, ymax = 9.5, fill = "#fdf0e3", colour = "#b8610f", linewidth = 0.35) +
  annotate("text", x = 77.5, y = 5, label = "Head growth\nby next visit", size = TS, fontface = "bold", colour = INK, lineheight = 0.85) +
  theme_void() + theme(plot.tag = element_text(size = FS + 2, face = "bold"), plot.tag.position = c(0, 1), plot.margin = margin(2, 2, 3, 2))
# j: every child with repeated head-size visits
vis <- unique(rbind(I[, .(id, locus, age = age0)], I[, .(id, locus, age = age0 + dt)]))
ord <- vis[, .(first = min(age), last = max(age)), by = .(id, locus)][order(factor(locus, GL), first)][, row := .I]
vis <- merge(vis, ord[, .(id, row)], by = "id")
labJ <- ord[, .(y = mean(row), N = .N), by = locus][, lab := sprintf("%s  n = %d", locus, N)][order(y)]
labJ[, y := c(0.09, 0.36, 0.63, 0.90) * nrow(ord)]   # evenly spaced labels, matched to the bands by colour
pJ <- ggplot() + geom_segment(data = ord, aes(x = first, xend = last, y = row, yend = row, colour = locus), linewidth = 0.1, alpha = 0.6) +
  geom_point(data = vis, aes(age, row, colour = locus), size = 0.05, stroke = 0.1) +
  geom_text(data = labJ, aes(x = 18.6, y = y, label = lab, colour = locus), hjust = 0, size = TS * 0.85, fontface = "bold", lineheight = 0.85) +
  scale_colour_manual(values = GENO5) + scale_x_continuous(breaks = seq(0, 18, 6), limits = c(0, 34), expand = c(0.01, 0)) + scale_y_continuous(expand = c(0.02, 0)) +
  labs(subtitle = sprintf("i  %s children, %s visit pairs", format(uniqueN(I$id), big.mark = ","), format(nrow(I), big.mark = ",")), x = "Age at visit (years)", y = NULL) +
  th + theme(axis.text.y = element_blank(), panel.grid.major.y = element_blank(), plot.margin = margin(2, 2, 5, 2))
# k: change in head size to the next visit against BMI at the visit, per genotype and pooled (partial residuals, as in A2_figure4.R)
adjf <- function(x, v) if (uniqueN(x[[v]]) > 1) paste("+", v) else ""
LV <- c(GL, "All carriers")
EE <- copy(PR)[, bin := cut(B0, unique(quantile(B0, 0:5 / 5)), include.lowest = TRUE), by = panel][
  , .(slope = slope[1], bmi = mean(B0), y = mean(pr), se = sd(pr) / sqrt(.N)), by = .(genotype = panel, bin)]
EE[, genotype := factor(genotype, LV)]
ln <- unique(EE[, .(genotype, slope)])[, .(x = c(-2.6, 2.6), y = slope * c(-2.6, 2.6)), by = .(genotype, slope)]
lb <- unique(PR[, .(genotype = panel, p)]); stopifnot(nrow(lb) == 5)
lb[, `:=`(lab = sprintf("%s\nP = %s", genotype, formatC(p, format = "g", digits = 1)), genotype = factor(genotype, LV))]
pK <- ggplot(EE, aes(bmi, y, colour = genotype)) + geom_hline(yintercept = 0, colour = MUTE, linewidth = 0.25) +
  geom_line(data = ln, aes(x, y), linewidth = 0.6) + geom_errorbar(aes(ymin = y - 1.96 * se, ymax = y + 1.96 * se), width = 0, linewidth = 0.4) + geom_point(size = 0.9) +
  geom_text(data = lb, aes(x = -2.6, y = 0.86, label = lab), hjust = 0, vjust = 1, size = TS, fontface = "bold", lineheight = 0.85) +
  facet_wrap(~genotype, ncol = 2) + scale_colour_manual(values = GENO5) + scale_x_continuous(breaks = c(-2, 0, 2)) + scale_y_continuous(breaks = c(-0.4, 0, 0.4)) +
  coord_cartesian(xlim = c(-2.7, 2.7), ylim = c(-0.5, 0.86)) +
  labs(subtitle = "k  BMI and later head growth", x = "BMI at the visit (Z)", y = "Change in head size (Z)") + th + theme(strip.text = element_blank(), panel.spacing = unit(0.35, "lines"))
# 2026-11-20 (Jon): the pooled panel gets its own, narrower y range so its slope is visible (the four genotype panels keep a
# common scale). Same points, line and P value; only the axis limits differ.
kpan <- function(gs, yl, brk, ytop, ylab, sub = NULL) { e <- droplevels(EE[genotype %in% gs]); l <- droplevels(ln[genotype %in% gs]); b <- droplevels(lb[genotype %in% gs])
  ggplot(e, aes(bmi, y, colour = genotype)) + geom_hline(yintercept = 0, colour = MUTE, linewidth = 0.25) +
    geom_line(data = l, aes(x, y), linewidth = 0.6) + geom_errorbar(aes(ymin = y - 1.96 * se, ymax = y + 1.96 * se), width = 0, linewidth = 0.4) + geom_point(size = 0.9) +
    geom_text(data = b, aes(x = -2.6, y = ytop, label = lab), hjust = 0, vjust = 1, size = TS, fontface = "bold", lineheight = 0.85) +
    facet_wrap(~genotype, ncol = 2) + scale_colour_manual(values = GENO5) + scale_x_continuous(breaks = c(-2, 0, 2)) + scale_y_continuous(breaks = brk) +
    coord_cartesian(xlim = c(-2.7, 2.7), ylim = c(yl, ytop)) + labs(subtitle = sub, x = "BMI at the visit (Z)", y = ylab) + th + theme(strip.text = element_blank(), panel.spacing = unit(0.35, "lines")) }
# 2026-11-21 (Jon): three across (16p del, 16p dup, 22q del / 22q dup, all carriers); genotype and P as each panel's coloured
# title so nothing overlaps the points; one shared axis title each way.  Same points, lines and P values as before.
kp1 <- function(g, yl, brk, ytop) { e <- droplevels(EE[genotype == g]); l <- droplevels(ln[genotype == g]); b <- lb[genotype == g]
  ggplot(e, aes(bmi, y, colour = genotype)) + geom_hline(yintercept = 0, colour = MUTE, linewidth = 0.25) +
    geom_line(data = l, aes(x, y), linewidth = 0.6) + geom_errorbar(aes(ymin = y - 1.96 * se, ymax = y + 1.96 * se), width = 0, linewidth = 0.4) + geom_point(size = 0.8) +
    scale_colour_manual(values = GENO5) + scale_x_continuous(breaks = c(-2, 0, 2)) + scale_y_continuous(breaks = brk) +
    coord_cartesian(xlim = c(-2.7, 2.7), ylim = c(yl, ytop)) + labs(subtitle = sprintf("%s
P = %s", g, formatC(b$p, format = "g", digits = 1)), x = NULL, y = NULL) + th +
    theme(plot.subtitle = element_text(colour = GENO5[[g]], face = "bold", size = FS - 1.3, lineheight = 0.85, margin = margin(b = 0.5)), axis.text = element_text(size = FS - 1.4)) }
pks <- c(lapply(GL, kp1, yl = -0.5, brk = c(-0.4, 0, 0.4), ytop = 0.5), list(kp1("All carriers", -0.13, c(-0.1, 0, 0.1), 0.13)))
tx <- function(l, ang = 0, fc = "plain", hj = 0.5, x = 0.5, y = 0.35) ggplot() + annotate("text", x = x, y = y, label = l, angle = ang, size = TS, colour = INK, fontface = fc, hjust = hj) + coord_cartesian(xlim = c(0, 1), ylim = c(0, 1), expand = FALSE, clip = "off") + theme_void() + theme(plot.margin = margin(0, 0, 0, 0))
pks[[1]] <- pks[[1]] + labs(y = "Head growth (Z)"); pks[[4]] <- pks[[4]] + labs(y = "Head growth (Z)")
pks <- lapply(pks, function(q) q + theme(axis.title.y = element_text(size = FS - 1, colour = INK), plot.margin = margin(1, 1.5, 0, 0.5), plot.title.position = "panel"))
pK <- tx("j  BMI predicts later head growth", fc = "bold", hj = 0, x = -0.13, y = 0.75) + pks[[1]] + pks[[2]] + pks[[3]] + pks[[4]] + pks[[5]] + plot_spacer() + tx("BMI at the visit (Z)") +
  plot_layout(design = "AAA
BCD
EFG
HHH", heights = c(0.2, 1, 1, 0.12))
hdr <- ggplot() + annotate("text", x = 0.5, y = 0.62, label = "Longitudinal model", size = (FS + 1.5) / 2.845, fontface = "bold", colour = INK) +
  annotate("segment", x = 0.02, xend = 0.98, y = 0.08, yend = 0.08, colour = INK, linewidth = 0.5) + xlim(0, 1) + ylim(0, 1) + theme_void() + theme(plot.margin = margin(0, 0, 2, 0))
col3 <- hdr / pI / pJ / pK + plot_layout(heights = c(0.055, 0.09, 0.4, 0.52))
ggsave(file.path(REPO, "figures", "COMET_ASD_Figure2_col3.png"), col3, width = 2.55, height = 3.75, dpi = 500, bg = "white")
print(unique(PR[, .(n_children = uniqueN(id), pairs = .N, slope = slope[1], p = p[1]), by = panel])); print(lb); cat("Figure 2 column 3 written\n")
