# F2c_col3.R for ages under 18 (Jon, 2026-11-21): reads by_genotype_panels_under18.rds (A9_by_genotype_under18.R); drawing unchanged.
# COMET-ASD Figure 2, compact version: the "Longitudinal model" column (panels i-k), drawn at its printed size (2.55 x 4.15 in).
# 2026-11-20 (Jon): largest text that fits, short panel titles, P values only (no slopes).  Same models and numbers as
# A7_by_genotype.R / A2_figure4.R (by_genotype_panels.rds; Head_growth_by_genotype_numbers.txt).  No new statistics.
#   # null model: none; Wald test of the BMI coefficient in each genotype's mixed model (A7).
# Output: figures/COMET_ASD_Figure2_col3.png, then joined to the discovery panels by F2_compose.py.
suppressPackageStartupMessages({ library(data.table); library(ggplot2); library(patchwork); library(lmerTest); library(splines) })
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
G <- readRDS("C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH_data/by_genotype_panels_under18.rds"); GO <- G$out; I <- G$I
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
labJ <- ord[, .(y = mean(row), N = .N), by = locus][, lab := sprintf("%s\nn = %d", locus, N)][order(y)]
labJ[, y := c(0.09, 0.36, 0.63, 0.90) * nrow(ord)]   # evenly spaced labels, matched to the bands by colour
pJ <- ggplot() + geom_segment(data = ord, aes(x = first, xend = last, y = row, yend = row, colour = locus), linewidth = 0.1, alpha = 0.6) +
  geom_point(data = vis, aes(age, row, colour = locus), size = 0.05, stroke = 0.1) +
  geom_text(data = labJ, aes(x = 18.6, y = y, label = lab, colour = locus), hjust = 0, size = TS, fontface = "bold", lineheight = 0.85) +
  scale_colour_manual(values = GENO5) + scale_x_continuous(breaks = seq(0, 18, 6), limits = c(0, 31), expand = c(0.01, 0)) + scale_y_continuous(expand = c(0.02, 0)) +
  labs(subtitle = sprintf("i  %s children, %s visit pairs", format(uniqueN(I$id), big.mark = ","), format(nrow(I), big.mark = ",")), x = "Age at visit (years)", y = NULL) +
  th + theme(axis.text.y = element_blank(), panel.grid.major.y = element_blank())
# k: change in head size to the next visit against BMI at the visit, per genotype and pooled (partial residuals, as in A2_figure4.R)
adjf <- function(x, v) if (uniqueN(x[[v]]) > 1) paste("+", v) else ""
LV <- c(GL, "All carriers")
EE <- rbindlist(lapply(LV, function(g) { x <- copy(if (g == "All carriers") I else I[locus == g])
  m <- lmer(as.formula(paste("dZ ~ Z0 + dt + sex", adjf(x, "cohort"), adjf(x, "locus"), "+ ns(age0, 3) + B0 + (1 | id)")), x)
  x[, pr := dZ - predict(m, re.form = NA) + fixef(m)["B0"] * B0]
  x[, bin := cut(B0, unique(quantile(B0, 0:5 / 5)), include.lowest = TRUE)]
  x[, .(genotype = g, slope = fixef(m)["B0"], bmi = mean(B0), y = mean(pr), se = sd(pr) / sqrt(.N)), by = bin] }))
EE[, genotype := factor(genotype, LV)]
ln <- unique(EE[, .(genotype, slope)])[, .(x = c(-2.6, 2.6), y = slope * c(-2.6, 2.6)), by = .(genotype, slope)]
lb <- merge(unique(EE[, .(genotype = as.character(genotype))]), GO$next_visit[, .(genotype, p)], by = "genotype")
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
pK4 <- kpan(GL, -0.5, c(-0.4, 0, 0.4), 0.86, "Change in head size (Z)", "j  BMI and later head growth") + theme(axis.title.x = element_blank())
pKA <- kpan("All carriers", -0.15, c(-0.1, 0, 0.1), 0.27, NULL)
pK <- pK4 / (pKA | plot_spacer()) + plot_layout(heights = c(2, 1))
hdr <- ggplot() + annotate("text", x = 0.5, y = 0.62, label = "Longitudinal model", size = (FS + 1.5) / 2.845, fontface = "bold", colour = INK) +
  annotate("segment", x = 0.02, xend = 0.98, y = 0.08, yend = 0.08, colour = INK, linewidth = 0.5) + xlim(0, 1) + ylim(0, 1) + theme_void() + theme(plot.margin = margin(0, 0, 2, 0))
col3 <- hdr / pI / pJ / pK + plot_layout(heights = c(0.055, 0.1, 0.3, 0.6))
ggsave(file.path(REPO, "figures", "COMET_ASD_Figure2_col3_under18.png"), col3, width = 2.55, height = 4.15, dpi = 500, bg = "white")
print(lb); cat("Figure 2 column 3 written\n")
