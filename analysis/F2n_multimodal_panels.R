# COMET-ASD Figure 2 k-n (2026-11-21): the core SRS model in CNV carriers, drawn at its printed size (2.55 x 2.75 in) to sit under
# the longitudinal column (h-j).  Drawing only: every number comes from analysis/A10_srs_multimodal.R (figures/srs_core_*.csv;
# participant-level scatter data COMET_ASD_ARPAH_data/srs_core_scatter.rds).  Core model = genotype x cohort + age + SRS form +
# sex, BMI, ASD PGS, BMI x sex, BMI x ASD PGS (Jon: "core factors only"; the full model is described in the legend).
#   k  importance: loss of out-of-sample R2 when each factor is removed (bars = mean of 50 cross-validation repeats; whiskers = spread);
#      subtitle = overall R2 gain and its permutation P
#   l  BMI and SRS by sex; m  BMI and SRS by ASD PGS (partial residuals of the core model for its BMI terms; lines = model slopes)
#   n  children ranked by the core model's added factors within genotype x cohort, age and form (fifths): SRS minus the benchmark
#      prediction; text = top minus bottom fifth (family bootstrap CI), and the AUC of the prediction for autism diagnosis
#   # null model: none here; the permutation P is computed in A10 (added factors permuted within genotype x cohort).
# Output: figures/COMET_ASD_Figure2_multimodal.png, joined under the longitudinal column by F2_compose_v2.py.
suppressPackageStartupMessages({ library(data.table); library(ggplot2); library(patchwork) })
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"; F <- file.path(REPO, "figures")
PRIV <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH_data"
DR <- fread(file.path(F, "srs_core_drop_analysis.csv")); BW <- fread(file.path(F, "srs_core_within_cell_by_fifth.csv")); TW <- fread(file.path(F, "srs_core_separation.csv"))
SL <- fread(file.path(F, "srs_core_bmi_slopes_by_sex_and_pgs.csv")); ACC <- fread(file.path(F, "srs_core_accuracy.csv")); S <- readRDS(file.path(PRIV, "srs_core_scatter.rds"))
H_MM <- 3.15   # printed height (in); column 3 + this = 6.9 in
INK <- "#1b2a3a"; MUTE <- "#6b7785"; GRID <- "#e6eaee"; FS <- 7; TS <- FS / 2.845; ACCOL <- "#7B241C"
th <- theme_minimal(base_size = FS) + theme(panel.grid.minor = element_blank(), panel.grid.major = element_line(colour = GRID, linewidth = 0.25),
        axis.title = element_text(colour = INK, size = FS - 0.8), axis.text = element_text(colour = "grey25", size = FS - 1.2), legend.position = "none",
        plot.subtitle = element_text(face = "bold", size = FS - 0.3, colour = INK, margin = margin(b = 1)), plot.title.position = "plot", plot.margin = margin(1, 3, 1, 2),
        axis.title.x = element_text(margin = margin(t = 0.5)), axis.title.y = element_text(margin = margin(r = 1)))
pv <- function(p) ifelse(p < 0.001, sub("e-0", "e-", sprintf("P = %.0e", p), fixed = TRUE), sprintf("P = %.2g", p))
gain <- ACC[grepl("^out-of-sample R2 gain", quantity), est]; pp <- ACC[grepl("^permutation P", quantity), est]
auc <- ACC[grepl("^AUC", quantity), est]; pauc <- ACC[grepl("^Mann-Whitney", quantity), est]
# ---- k: importance
LBL <- c(BMI = "BMI", `ASD PGS` = "ASD PGS", `BMI x ASD PGS` = "BMI \u00d7 ASD PGS", `BMI x sex` = "BMI \u00d7 sex", Sex = "Sex")
DR[, lab := factor(LBL[factor], rev(LBL[factor]))]
pk <- ggplot(DR, aes(1000 * loss_r2, lab)) + geom_col(fill = ACCOL, width = 0.62, alpha = 0.85) +
  geom_errorbar(aes(xmin = 1000 * lo, xmax = 1000 * hi), width = 0.25, linewidth = 0.3, colour = "grey20", orientation = "y") +
  scale_x_continuous(expand = expansion(mult = c(0, 0.05))) +
  labs(subtitle = sprintf("k  Factor importance (R\u00b2 gain %.3f, %s)", gain, if (pp <= 1 / 1000 + 1e-9) "P < 0.001" else pv(pp)), x = "Loss of R\u00b2 when removed (\u00d710\u207b\u00b3)", y = NULL) + th +
  theme(panel.grid.major.y = element_blank(), axis.text.y = element_text(size = FS - 1.4, colour = INK))
# ---- l, m: scatters
# binned means (fifths of BMI within each group, mean and SE of the partial residual) with the model's slope for each group drawn
# through the group mean; individual points are too dense to read at this size
sc <- function(x, grp, cols, lines, sub) { x <- copy(x)[, g := grp]
  bn <- x[, .(b = cut(rank(BMI, ties.method = "first"), 5, labels = FALSE), BMI, pr_bmi), by = g][, .(BMI = mean(BMI), m = mean(pr_bmi), se = sd(pr_bmi) / sqrt(.N)), by = .(g, b)]
  ln <- merge(x[, .(mb = mean(BMI), mr = mean(pr_bmi)), by = g], lines, by = "g")[, .(BMI = c(-2, 3), fit = mr + est * (c(-2, 3) - mb)), by = .(g, est, p)]
  lb <- unique(ln[, .(g, est)])[, txt := sprintf("%+.2f", est)]
  ggplot(bn, aes(BMI, m, colour = g)) + geom_hline(yintercept = 0, colour = MUTE, linewidth = 0.2) + geom_line(data = ln, aes(BMI, fit), linewidth = 0.6) +
    geom_pointrange(aes(ymin = m - se, ymax = m + se), size = 0.12, linewidth = 0.3, position = position_dodge(width = 0.15)) +
    annotate("text", x = c(-2.35, 0.65), y = 0.76, label = sprintf("%s %s", names(cols), lb[match(names(cols), g), txt]), colour = cols, hjust = 0, size = TS * 0.72, fontface = "bold") +
    scale_colour_manual(values = cols) + coord_cartesian(xlim = c(-2.4, 3.3), ylim = c(-0.6, 0.85)) + scale_x_continuous(breaks = c(-2, 0, 2)) + scale_y_continuous(breaks = c(-0.4, 0, 0.4)) +
    labs(subtitle = sub, x = "BMI (Z)", y = "SRS (SD)") + th }
CS <- c(girls = "#C0392B", boys = "#2E86C1"); CP <- c(`low PGS` = "#C0392B", `high PGS` = "#2E86C1"); names(CP) <- c("low", "high")
ps <- SL[panel == "sex" & group == "interaction", p]; pg <- SL[panel == "ASD PGS" & group == "interaction", p]
pl <- sc(S, ifelse(S$male == 1, "boys", "girls"), CS, SL[panel == "sex" & group != "interaction", .(g = group, est, p)], sprintf("l  Sex, %s", pv(ps)))
sp <- S[pgs_s_m == 0]
pm <- sc(sp, ifelse(sp$pgs_s < 0, "low", "high"), CP, SL[panel == "ASD PGS" & group != "interaction", .(g = ifelse(grepl("^low", group), "low", "high"), est, p)], sprintf("m  ASD PGS, %s", pv(pg)))
# ---- n: separation
t1 <- TW[grepl("^SRS", quantity)]
rr <- ACC[grepl("^correlation", quantity)]; prr <- ACC[quantity == "P (correlation)", est]
lab <- sprintf("SRS  r = %.2f, %s\nASD Dx  AUC = %.2f, %s", rr$est, pv(prr), auc, pv(pauc))
pn <- ggplot(BW, aes(factor(fifth), srs_vs_bench)) + geom_hline(yintercept = 0, colour = MUTE, linewidth = 0.25) +
  geom_col(fill = ACCOL, width = 0.65, alpha = 0.85) + geom_errorbar(aes(ymin = srs_vs_bench - 1.96 * se, ymax = srs_vs_bench + 1.96 * se), width = 0.2, linewidth = 0.3, colour = "grey20") +
  annotate("text", x = 0.5, y = 0.95, label = lab, hjust = 0, vjust = 1, size = TS * 0.75, lineheight = 0.9, colour = INK) +
  scale_x_discrete(labels = c("low", "2", "3", "4", "high")) + scale_y_continuous(breaks = c(-0.4, 0, 0.4)) + coord_cartesian(ylim = c(-0.45, 0.95)) +
  labs(subtitle = "n  Factors predict autistic traits and diagnosis", x = "Prediction scores of CNV carriers from sex, BMI and PGS", y = "SRS (SD)") + th +
  theme(panel.grid.major.x = element_blank(), axis.title.y = element_text(margin = margin(r = 3), lineheight = 0.9))
hdr <- ggplot() + annotate("text", x = 0.5, y = 0.58, label = "Growth, sex and genetic background\npredict autistic traits in CNV carriers", size = (FS + 1.5) / 2.845, fontface = "bold", colour = INK, lineheight = 0.95) +
  annotate("segment", x = 0.02, xend = 0.98, y = 0.04, yend = 0.04, colour = INK, linewidth = 0.5) + xlim(0, 1) + ylim(0, 1) + theme_void() + theme(plot.margin = margin(0, 0, 1, 0))
fig <- wrap_elements(full = hdr) / wrap_elements(full = pk) / wrap_elements(full = (pl | pm)) / wrap_elements(full = pn) + plot_layout(heights = c(0.11, 0.25, 0.35, 0.29))
ggsave(file.path(F, "COMET_ASD_Figure2_multimodal.png"), fig, width = 2.55, height = H_MM, dpi = 500, bg = "white")
print(DR[, .(factor, loss_r2, lo, hi)]); print(SL); print(ACC); cat(lab, "\nmultimodal panels written\n")
