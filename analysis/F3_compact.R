# COMET-ASD Figure 3 (sleep in both arms), compact version (2026-11-20, Jon): drawn at its printed size with the largest text
# that fits, short panel titles (phrases), and P values only inside the panels (no effect sizes, no n).
# Same aggregate numbers as A2_figure4.R (panels F-I there); sources are listed in that script.  No new statistics.
# Device: Dreem headband EEG in both arms (G2MH carriers; Simons Sleep Project).
# Output: figures/COMET_ASD_Figure3_sleep.png (4.4 x 2.65 in; insert at 317 x 191 pt)
suppressPackageStartupMessages({ library(data.table); library(ggplot2); library(patchwork) })
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
INK <- "#1b2a3a"; MUTE <- "#6b7785"; GRID <- "#e6eaee"
ARM <- c(gene = "#3b82d6", pheno = "#ef8a2b"); ARM_D <- c(gene = "#24599c", pheno = "#b8610f"); ARM_L <- c(gene = "#e6f0fb", pheno = "#fdf0e3")
FS <- 7; TS <- FS / 2.845                      # 7 pt text everywhere; TS = the same size for geom_text
th <- theme_minimal(base_size = FS) + theme(panel.grid.minor = element_blank(), panel.grid.major.y = element_blank(), panel.grid.major.x = element_line(colour = GRID, linewidth = 0.3),
        axis.title = element_text(colour = INK, size = FS), axis.text.x = element_text(colour = MUTE, size = FS - 0.5), axis.text.y = element_text(colour = INK, size = FS, lineheight = 0.85),
        plot.title = element_text(face = "bold", size = FS + 0.5, colour = INK, margin = margin(b = 2)), plot.title.position = "plot", legend.position = "none",
        plot.margin = margin(3, 4, 2, 2), axis.title.x = element_text(margin = margin(t = 1)))
strip <- function(arm, label) ggplot() + annotate("rect", xmin = 0, xmax = 1, ymin = 0, ymax = 1, fill = ARM_L[arm], colour = ARM_D[arm], linewidth = 0.4) +
  annotate("text", x = 0.5, y = 0.5, label = label, fontface = "bold", size = (FS + 0.5) / 2.845, colour = ARM_D[arm]) +
  scale_x_continuous(limits = c(0, 1), expand = c(0, 0)) + scale_y_continuous(limits = c(0, 1), expand = c(0, 0)) + theme_void() + theme(plot.margin = margin(0, 2, 1, 2))
pl <- function(p) paste0("P = ", formatC(p, format = "g", digits = 1))
forest <- function(d, arm, xlim, xlab, ptx, brk) ggplot(d, aes(est, lab)) + geom_vline(xintercept = 0, colour = MUTE, linewidth = 0.3) +
  geom_errorbar(aes(xmin = est - 1.96 * se, xmax = est + 1.96 * se), width = 0, linewidth = 0.7, colour = ARM[arm], orientation = "y") +
  geom_point(size = 1.8, colour = ARM[arm]) + geom_text(aes(x = ptx, label = txt), colour = INK, size = TS, hjust = 0) +
  scale_x_continuous(breaks = brk) + coord_cartesian(xlim = xlim) + labs(x = xlab, y = NULL) + th
# A, B: sleep depth (share of sleep in N3)
dA <- data.table(lab = c("16p11.2", "22q11.2"), est = c(0.2762, 0.3067), se = c(0.1170, 0.1005), txt = pl(c(0.023, 0.003)))
dB <- data.table(lab = "Autistic vs.\nsiblings", est = 0.0711, se = 0.0950, txt = pl(0.46))
for (x in list(dA, dB)) x[, lab := factor(lab, rev(lab))]
pA <- forest(dA, "gene", c(-0.2, 0.95), "Sleep depth per added copy (SD)", 0.58, c(0, 0.3, 0.6)) + labs(title = "A  Sleep depth by copy number")
pB <- forest(dB, "pheno", c(-0.2, 0.95), "Sleep depth difference (SD)", 0.58, c(0, 0.3, 0.6)) + labs(title = "B  Sleep depth in autism")
# C: sleep efficiency and Penn CNB accuracy in carriers
dC <- data.table(lab = c("16p11.2 del", "16p11.2 dup", "22q11.2 del", "22q11.2 dup", "All carriers"),
                 est = c(0.2591, NA, 0.0493, 0.3504, 0.3239), lo = c(-0.0428, NA, -0.4400, 0.1369, 0.1606), hi = c(0.5610, NA, 0.5387, 0.5638, 0.4871), p = c(0.080, NA, 0.83, 0.0029, 0.00023))
dC[, `:=`(lab = factor(lab, rev(lab)), txt = ifelse(is.na(est), "n = 3", pl(p)), pooled = lab == "All carriers")]
pC <- ggplot(dC, aes(est, lab)) + geom_vline(xintercept = 0, colour = MUTE, linewidth = 0.3) +
  geom_errorbar(aes(xmin = lo, xmax = hi), width = 0, linewidth = 0.7, colour = ARM["gene"], orientation = "y", na.rm = TRUE) +
  geom_point(aes(size = pooled, shape = pooled), colour = ARM_D["gene"], fill = ARM["gene"], na.rm = TRUE) +
  scale_size_manual(values = c(`FALSE` = 1.7, `TRUE` = 2.6)) + scale_shape_manual(values = c(`FALSE` = 21, `TRUE` = 23)) +
  geom_text(aes(x = 0.66, label = txt, fontface = ifelse(pooled, "bold", "plain")), colour = INK, size = TS, hjust = 0) +
  scale_x_continuous(breaks = c(-0.5, 0, 0.5)) + coord_cartesian(xlim = c(-0.5, 1.25)) +
  labs(title = "C  Sleep efficiency and cognition", x = "Cognitive accuracy (Z)", y = NULL) + th
# D: sleep efficiency and Vineland (Simons Sleep Project)
dD <- data.table(dom = rep(c("Composite", "Communication", "Daily living", "Socialization"), each = 3), grp = rep(c("All children", "Autistic", "Siblings"), 4),
                 est = c(2.513, 2.117, 2.881, 2.420, 3.290, 1.598, 2.376, 2.640, 2.130, 3.058, 2.156, 3.907),
                 se = c(0.999, 1.367, 1.325, 0.891, 1.268, 1.232, 1.169, 1.564, 1.514, 1.171, 1.598, 1.548))
dD[, `:=`(dom = factor(dom, rev(unique(dom))), grp = factor(grp, c("Siblings", "Autistic", "All children")))]
GC <- c("All children" = "#b8610f", "Autistic" = "#ef8a2b", "Siblings" = "#8b97a3")
key <- data.table(grp = factor(c("All children", "Autistic", "Siblings"), levels(dD$grp)), x = 7.6, y = c(2.75, 2.25, 1.75))
pD <- ggplot(dD, aes(est, dom, colour = grp, shape = grp)) + geom_vline(xintercept = 0, colour = MUTE, linewidth = 0.3) +
  geom_errorbar(aes(xmin = est - 1.96 * se, xmax = est + 1.96 * se), width = 0, linewidth = 0.55, orientation = "y", position = position_dodge(0.7)) +
  geom_point(aes(size = grp), position = position_dodge(0.7), fill = "white", stroke = 0.7) +
  geom_text(data = key, aes(x, y, label = grp), hjust = 0, size = TS, fontface = "bold") +
  annotate("text", x = 7.6, y = 4.22, label = "P = 0.01", hjust = 0, size = TS, colour = INK, fontface = "bold") +   # all children, composite (ssp_sleep_cognition_results.csv)
  scale_colour_manual(values = GC) + scale_shape_manual(values = c("All children" = 18, "Autistic" = 16, "Siblings" = 21)) +
  scale_size_manual(values = c("All children" = 2.4, "Autistic" = 1.5, "Siblings" = 1.3)) +
  scale_x_continuous(breaks = c(0, 2.5, 5)) + coord_cartesian(xlim = c(-1.5, 14)) +
  labs(title = "D  Sleep efficiency and adaptive function", x = "Vineland points", y = NULL) + th
fig <- (strip("gene", "Gene-first: CNV carriers") | strip("pheno", "Phenotype-first: idiopathic autism")) / (pA | pB) / (pC | pD) + plot_layout(heights = c(0.13, 0.5, 1))
ggsave(file.path(REPO, "figures", "COMET_ASD_Figure3_sleep.png"), fig, width = 4.4, height = 2.65, dpi = 600, bg = "white")
cat("Figure 3 written\n")
