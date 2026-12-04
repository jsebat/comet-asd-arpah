# COMET-ASD Figure 4: the primary longitudinal model run on day-one data (head growth in CNV carriers).
# Reads the panel data written by A1_worked_example.R (participant-level, outside the repository) and draws
#   A  schematic of the design          B  the day-one data (visits per child)
#   C  BMI at a visit vs later head growth   D  out-of-sample prediction, benchmark vs + BMI   E  calibration
# Output: figures/COMET_ASD_Figure4.png
suppressPackageStartupMessages({ library(data.table); library(ggplot2); library(patchwork); library(lmerTest); library(splines) })
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
P <- readRDS("C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH_data/worked_example_panels.rds")
INK <- "#1b2a3a"; MUTE <- "#6b7785"; GRID <- "#e6eaee"
GENO <- c("16p11.2 del" = "#0072B2", "16p11.2 dup" = "#E69F00", "22q11.2 del" = "#009E73", "22q11.2 dup" = "#CC79A7")
MOD <- c("Benchmark" = "#8b97a3", "Benchmark + BMI" = "#C0392B")
th <- theme_minimal(base_size = 13) + theme(panel.grid.minor = element_blank(), panel.grid.major = element_line(colour = GRID, linewidth = 0.4),
        axis.title = element_text(colour = INK), axis.text = element_text(colour = MUTE), plot.title = element_text(face = "bold", size = 13.5, colour = INK),
        plot.subtitle = element_text(size = 11, colour = MUTE), legend.position = "none", plot.title.position = "plot")

# ------------------------------------------------------------------ A: schematic
box <- function(x0, x1, y0, y1, fill, col) annotate("rect", xmin = x0, xmax = x1, ymin = y0, ymax = y1, fill = fill, colour = col, linewidth = 0.7)
txt <- function(x, y, l, size = 4.1, face = "plain", col = INK, ...) annotate("text", x = x, y = y, label = l, size = size, fontface = face, colour = col, lineheight = 0.95, ...)
arr <- function(x0, x1, y0, y1 = y0, col = INK) annotate("segment", x = x0, xend = x1, y = y0, yend = y1, colour = col, linewidth = 0.9, arrow = arrow(length = unit(0.1, "in"), type = "closed"))
pA <- ggplot() + xlim(0, 100) + ylim(0, 30) +
  # step 1: a visit
  box(1, 22, 6, 26, "#e6f0fb", "#24599c") + txt(11.5, 23.3, "At any clinic visit", face = "bold") +
  txt(11.5, 14.5, "genotype\nage, sex\nhead size now\nBMI now", size = 3.9) + txt(11.5, 3.2, "predictors: data up to the visit", size = 3.5, col = MUTE) +
  arr(23, 31, 16) + txt(27, 19.3, "6 months\nto 3 years", size = 3.4, col = MUTE) +
  # step 2: outcome
  box(32, 50, 6, 26, "#fdf0e3", "#b8610f") + txt(41, 23.3, "Next visit", face = "bold") + txt(41, 14.5, "change in\nhead size\n(Z score)", size = 3.9) +
  txt(41, 3.2, "outcome", size = 3.5, col = MUTE) + arr(51, 58, 16) +
  # step 3: the modifier effect, one analysis per genotype (2026-11-19, Jon: no pass / fail step; the benchmark comparison is no longer drawn)
  box(59, 80, 6, 26, "#f1f3f5", "#6b7785") + txt(69.5, 23.3, "In each genotype", face = "bold") +
  txt(69.5, 14.5, "effect of BMI\non the change;\ndo genotypes differ?", size = 3.9) +
  txt(69.5, 3.2, "one analysis per genotype", size = 3.5, col = MUTE) + arr(81, 86, 16) +
  # step 4: prediction
  box(87, 99.5, 6, 26, "#e6f5ec", "#22774c") + txt(93.25, 23.3, "Then predict", face = "bold") + txt(93.25, 14.5, "fix the model,\ntest in unseen\nchildren\nand sites", size = 3.9) +
  labs(title = "A   One model: from a clinic visit to the effect of a modifier, then to prediction") + theme_void(base_size = 13) +
  theme(plot.title = element_text(face = "bold", size = 13.5, colour = INK))

# ------------------------------------------------------------------ B-E: head growth and BMI, one combined dataset by genotype (A7_by_genotype.R)
G <- readRDS("C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH_data/by_genotype_panels.rds")
GO <- G$out; I <- G$I
GL <- c("16p11.2 del", "16p11.2 dup", "22q11.2 del", "22q11.2 dup")
GENO5 <- c(GENO, "All carriers" = INK)
# B: every child with repeated head-size visits, by genotype
vis <- unique(rbind(I[, .(id, locus, age = age0)], I[, .(id, locus, age = age0 + dt)]))
ord <- vis[, .(first = min(age), last = max(age)), by = .(id, locus)][order(factor(locus, GL), first)][, row := .I]
vis <- merge(vis, ord[, .(id, row)], by = "id")
labB <- ord[, .(y = mean(row), N = .N), by = locus][, lab := sprintf("%s\n%d children", locus, N)][order(y)]
for (i in 2:nrow(labB)) if (labB$y[i] - labB$y[i - 1] < 42) labB$y[i] <- labB$y[i - 1] + 42
pB <- ggplot() + geom_segment(data = ord, aes(x = first, xend = last, y = row, yend = row, colour = locus), linewidth = 0.22, alpha = 0.6) +
  geom_point(data = vis, aes(age, row, colour = locus), size = 0.3) +
  geom_text(data = labB, aes(x = 18.4, y = y, label = lab, colour = locus), hjust = 0, size = 3.6, fontface = "bold", lineheight = 0.9) +
  scale_colour_manual(values = GENO) + scale_x_continuous(breaks = seq(0, 18, 3), limits = c(0, 24.5), expand = c(0.01, 0)) + scale_y_continuous(expand = c(0.02, 0)) +
  labs(title = "B   Data in hand", subtitle = sprintf("%s carrier children with repeated head-size visits\n(%s pairs); each line is one child", format(uniqueN(I$id), big.mark = ","), format(nrow(I), big.mark = ",")),
       x = "Age at visit (years)", y = NULL) + th + theme(axis.text.y = element_blank(), panel.grid.major.y = element_blank())
# C, D: forest plots by genotype
fg <- function(d, nlab, xlab, xl, ptx) { d <- copy(d); d[, lab := factor(sprintf("%s\n%s", genotype, nlab), levels = rev(sprintf("%s\n%s", genotype, nlab)))]
  d[, all := genotype == "All carriers"]
  ggplot(d, aes(beta, lab, colour = genotype)) + geom_vline(xintercept = 0, colour = MUTE, linewidth = 0.4) +
    geom_errorbar(aes(xmin = beta - 1.96 * se, xmax = beta + 1.96 * se), width = 0, linewidth = 0.9, orientation = "y") +
    geom_point(aes(size = all, shape = all)) + scale_size_manual(values = c(`FALSE` = 3.4, `TRUE` = 4.8)) + scale_shape_manual(values = c(`FALSE` = 16, `TRUE` = 18)) +
    geom_text(aes(x = ptx, label = sprintf("%.2f   P = %s", beta, formatC(p, format = "g", digits = 1))), hjust = 0, size = 3.6, colour = INK) +
    scale_colour_manual(values = GENO5) + coord_cartesian(xlim = xl) + labs(x = xlab, y = NULL) + th +
    theme(axis.text.y = element_text(colour = INK, size = 10.5, lineheight = 0.9), panel.grid.major.y = element_blank()) }
sv <- GO$same_visit[genotype != "All carriers"]; nv <- GO$next_visit[genotype != "All carriers"]   # one analysis per genotype, no pooled row
pC <- fg(sv, sprintf("%d children", sv$children), "Head size (Z) per SD of BMI, same visit (95% CI)", c(-0.05, 1.75), 1.2) +
  labs(title = "C   Higher BMI, larger head in every genotype;\n     the strength differs by genotype", subtitle = sprintf("Same visit; difference between genotypes P = %s", formatC(GO$same_visit_heterogeneity_p, format = "g", digits = 1)))
pD <- fg(nv, sprintf("%d children", nv$children), "Later head growth (Z) per SD of BMI (95% CI)", c(-0.06, 0.30), 0.19) +
  labs(title = "D   BMI is followed by faster head growth\n     in 16p11.2 deletion, not in 22q11.2 deletion", subtitle = sprintf("Change to the next visit; difference between genotypes P = %s", formatC(GO$next_visit_heterogeneity_p, format = "g", digits = 1)))
# E: later head growth against BMI at the visit, genotype by genotype (the data behind panel D).
#    Partial residual with respect to BMI from each genotype's own model (one analysis per genotype; covariates as in A7).
adjf <- function(x, v) if (uniqueN(x[[v]]) > 1) paste("+", v) else ""
# 2026-11-19 (Jon): add the pooled test of all four genotypes as a fifth facet. Same model as A7 f2 on all carriers
#   (genotype and cohort as covariates), so its slope and P equal the "All carriers" row of Head_growth_by_genotype_numbers.txt.
GL5 <- c("16p11.2 del", "16p11.2 dup", "All carriers", "22q11.2 del", "22q11.2 dup")   # 3 columns: rows by locus, pooled top right
EE <- rbindlist(lapply(c(GL, "All carriers"), function(g) { x <- copy(if (g == "All carriers") I else I[locus == g])
  m <- lmer(as.formula(paste("dZ ~ Z0 + dt + sex", adjf(x, "cohort"), adjf(x, "locus"), "+ ns(age0, 3) + B0 + (1 | id)")), x)
  x[, pr := dZ - predict(m, re.form = NA) + fixef(m)["B0"] * B0]
  x[, bin := cut(B0, unique(quantile(B0, 0:5 / 5)), include.lowest = TRUE)]
  x[, .(genotype = g, slope = fixef(m)["B0"], bmi = mean(B0), y = mean(pr), se = sd(pr) / sqrt(.N)), by = bin] }))
EE[, genotype := factor(genotype, GL5)]
ln <- unique(EE[, .(genotype, slope)])[, .(x = c(-2.6, 2.6), y = slope * c(-2.6, 2.6)), by = .(genotype, slope)]
# P values and n come from the models in A7 (per genotype, and pooled); they were a separate forest panel until 2026-11-19 (Jon: duplicative)
lb <- merge(unique(EE[, .(genotype = as.character(genotype), slope)]), GO$next_visit[, .(genotype, children, p)], by = "genotype")
lb[, `:=`(genotype = factor(genotype, GL5), lab = sprintf("%s, %d children\n%+.2f per SD, P = %s", genotype, children, slope, formatC(p, format = "g", digits = 1)))]
pE <- ggplot(EE, aes(bmi, y, colour = genotype)) + geom_hline(yintercept = 0, colour = MUTE, linewidth = 0.4) +
  geom_line(data = ln, aes(x, y), linewidth = 0.9) +
  geom_errorbar(aes(ymin = y - 1.96 * se, ymax = y + 1.96 * se), width = 0, linewidth = 0.6) + geom_point(size = 2.4) +
  geom_text(data = lb, aes(x = -2.6, y = 0.5, label = lab), hjust = 0, vjust = 1, size = 3.2, fontface = "bold", lineheight = 0.9) +
  facet_wrap(~genotype, ncol = 3) + scale_colour_manual(values = GENO5) + coord_cartesian(xlim = c(-2.7, 2.7), ylim = c(-0.5, 0.52)) +
  labs(title = "C   BMI and later head growth, by genotype and pooled", subtitle = sprintf("Dots: fifths of BMI (mean, 95%% CI); line: fitted slope.\nGenotypes differ, P = %s; pooled over all four, P = %s", formatC(GO$next_visit_heterogeneity_p, format = "g", digits = 1), formatC(GO$next_visit[genotype == "All carriers"]$p, format = "g", digits = 1)),
       x = "BMI at the visit (Z score)", y = "Change in head size to the next visit (Z)") + th + theme(strip.text = element_blank(), panel.spacing = unit(0.9, "lines"))

# ------------------------------------------------------------------ F-I: sleep in both arms (Dreem headband EEG)
# Aggregate results of the CNV-sleep-wearables pipeline (Expanse: g2mh_data/simons_sleep_DS0000089/tmp/tables/).
#   g2mh_headband_mirror_results.csv (term copy_c, outcome DI_over_TST = N3 / total sleep time)
#   ssp_asd_models.csv (model primary, outcome DI_over_TST): autistic vs sibling, Simons Sleep Project
#   ssp_sleep_cognition_results.csv (sleep = SE): Vineland points per 1 SD of sleep efficiency, autistic children + siblings
ARM <- c(gene = "#3b82d6", pheno = "#ef8a2b"); ARM_D <- c(gene = "#24599c", pheno = "#b8610f"); ARM_L <- c(gene = "#e6f0fb", pheno = "#fdf0e3")   # as in Figure 1
strip <- function(arm, label) ggplot() + annotate("rect", xmin = 0, xmax = 1, ymin = 0, ymax = 1, fill = ARM_L[arm], colour = ARM_D[arm], linewidth = 0.6) +
  annotate("text", x = 0.012, y = 0.5, label = label, hjust = 0, fontface = "bold", size = 4.6, colour = ARM_D[arm]) +
  scale_x_continuous(limits = c(0, 1), expand = c(0, 0)) + scale_y_continuous(limits = c(0, 1), expand = c(0, 0)) + theme_void()
forest <- function(d, arm, xlim, xlab, ptx) ggplot(d, aes(est, lab)) + geom_vline(xintercept = 0, colour = MUTE, linewidth = 0.4) +
  geom_errorbar(aes(xmin = est - 1.96 * se, xmax = est + 1.96 * se), width = 0, linewidth = 0.9, colour = ARM[arm], orientation = "y") +
  geom_point(size = 3.6, colour = ARM[arm]) + geom_text(aes(x = ptx, label = txt), colour = INK, size = 3.6, hjust = 0, lineheight = 0.9) +
  coord_cartesian(xlim = xlim) + labs(x = xlab, y = NULL) + th + theme(axis.text.y = element_text(colour = INK, size = 11.5), panel.grid.major.y = element_blank())
ptxt <- function(p, n = NULL) paste0("P = ", formatC(p, format = "g", digits = 1), if (!is.null(n)) paste0("\nn = ", n))
dF <- data.table(lab = c("16p11.2,\nper added copy", "22q11.2,\nper added copy"), est = c(0.2762, 0.3067), se = c(0.1170, 0.1005), txt = ptxt(c(0.023, 0.003), c(64, 80)))
dG <- data.table(lab = "Autistic vs.\nsiblings", est = 0.0711, se = 0.0950, txt = ptxt(0.46, 189))
for (x in list(dF, dG)) x[, lab := factor(lab, rev(lab))]
pF <- forest(dF, "gene", c(-0.2, 0.85), "Sleep depth difference (SD, 95% CI)", 0.6) +
  labs(title = "A   Each added gene copy deepens sleep", subtitle = "Share of sleep in deep (N3) sleep; G2MH carriers")
pG <- forest(dG, "pheno", c(-0.2, 0.85), "Sleep depth difference (SD, 95% CI)", 0.6) +
  labs(title = "B   No shift in idiopathic autism as a group", subtitle = "Same measure; Simons Sleep Project")
# H: carriers, sleep efficiency -> Penn CNB accuracy composite (11 tests), z per +10 points of sleep efficiency.
#    empatica_1309_analysis/aim3/figures/aim3_SE_cnb_by_group.csv (code/44_aim3_stratified.R); 16p11.2 dup n = 3, not estimated.
dH <- data.table(lab = c("16p11.2 del", "16p11.2 dup", "22q11.2 del", "22q11.2 dup", "All carriers"), n = c(11, 3, 21, 23, 58),
                 est = c(0.2591, NA, 0.0493, 0.3504, 0.3239), lo = c(-0.0428, NA, -0.4400, 0.1369, 0.1606), hi = c(0.5610, NA, 0.5387, 0.5638, 0.4871),
                 p = c(0.080, NA, 0.83, 0.0029, 0.00023))
dH[, `:=`(lab = factor(lab, rev(lab)), txt = ifelse(is.na(est), sprintf("n = %d, too few", n), sprintf("P = %s, n = %d", formatC(p, format = "g", digits = 1), n)), pooled = lab == "All carriers")]
pH <- ggplot(dH, aes(est, lab)) + geom_vline(xintercept = 0, colour = MUTE, linewidth = 0.4) +
  geom_errorbar(aes(xmin = lo, xmax = hi), width = 0, linewidth = 0.9, colour = ARM["gene"], orientation = "y", na.rm = TRUE) +
  geom_point(aes(size = pooled, shape = pooled), colour = ARM_D["gene"], fill = ARM["gene"], na.rm = TRUE) +
  scale_size_manual(values = c(`FALSE` = 3.4, `TRUE` = 5)) + scale_shape_manual(values = c(`FALSE` = 21, `TRUE` = 23)) +
  geom_text(aes(x = 0.68, label = txt), colour = INK, size = 3.6, hjust = 0) + coord_cartesian(xlim = c(-0.5, 1.15)) +
  labs(title = "C   Better sleep efficiency, higher cognitive accuracy", subtitle = "Penn cognitive battery, accuracy composite (11 tests); 58 G2MH carriers",
       x = "Accuracy (Z) per +10 points of sleep efficiency (95% CI)", y = NULL) + th + theme(axis.text.y = element_text(colour = INK, size = 11.5), panel.grid.major.y = element_blank())
# I: Simons Sleep Project, sleep efficiency -> Vineland, pooled and by group (se_vin_models.csv, version SE_pipeline: model A = pooled, INT = group slopes)
dI <- data.table(dom = rep(c("Composite", "Communication", "Daily living", "Socialization"), each = 3), grp = rep(c("All children", "Autistic", "Siblings"), 4),
                 est = c(2.513, 2.117, 2.881, 2.420, 3.290, 1.598, 2.376, 2.640, 2.130, 3.058, 2.156, 3.907),
                 se = c(0.999, 1.367, 1.325, 0.891, 1.268, 1.232, 1.169, 1.564, 1.514, 1.171, 1.598, 1.548))
dI[, `:=`(dom = factor(dom, rev(unique(dom))), grp = factor(grp, c("Siblings", "Autistic", "All children")))]
GC <- c("All children" = "#b8610f", "Autistic" = "#ef8a2b", "Siblings" = "#8b97a3")
pI <- ggplot(dI, aes(est, dom, colour = grp, shape = grp)) + geom_vline(xintercept = 0, colour = MUTE, linewidth = 0.4) +
  geom_errorbar(aes(xmin = est - 1.96 * se, xmax = est + 1.96 * se), width = 0, linewidth = 0.8, orientation = "y", position = position_dodge(0.62)) +
  geom_point(aes(size = grp), position = position_dodge(0.62), fill = "white", stroke = 1.2) +
  geom_text(data = dI[dom == "Composite"], aes(x = est + 1.96 * se + 0.25, label = grp), hjust = 0, size = 3.6, fontface = "bold", position = position_dodge(0.62)) +
  scale_colour_manual(values = GC) + scale_shape_manual(values = c("All children" = 18, "Autistic" = 16, "Siblings" = 21)) +
  scale_size_manual(values = c("All children" = 4.6, "Autistic" = 3, "Siblings" = 2.6)) + coord_cartesian(xlim = c(-1.5, 9.5)) +
  labs(title = "D   Better sleep efficiency, higher adaptive function", subtitle = "Vineland; 179 children (92 autistic, 87 siblings); the two groups do not differ",
       x = "Vineland points per SD of sleep efficiency (95% CI)", y = NULL) + th + theme(axis.text.y = element_text(colour = INK, size = 11.5), panel.grid.major.y = element_blank())
# J, K: the same question in both arms on one scale (analysis/A5_power.R; figures/power_by_arm.txt)
dJ <- data.table(lab = c("Gene-first\n58 carriers", "Phenotype-first\n179 children"), arm = c("gene", "pheno"), est = c(0.5266, 0.1429), se = c(0.1319, 0.0568), n80 = c(29, 223))
dJ[, lab := factor(lab, rev(lab))]
pJ <- ggplot(dJ, aes(est, lab, colour = arm)) + geom_vline(xintercept = 0, colour = MUTE, linewidth = 0.4) +
  geom_errorbar(aes(xmin = est - 1.96 * se, xmax = est + 1.96 * se), width = 0, linewidth = 1.1, orientation = "y") + geom_point(size = 4.2) +
  geom_text(aes(x = est, label = sprintf("%.2f", est)), vjust = -1.1, size = 4, colour = INK, fontface = "bold") +
  scale_colour_manual(values = ARM) + coord_cartesian(xlim = c(-0.05, 0.85)) +
  labs(title = "J   One question, two arms: the effect is 3.7 times larger in carriers", subtitle = "Function (cognitive accuracy or Vineland composite) per SD of sleep efficiency",
       x = "Effect (SD per SD, 95% CI)", y = NULL) + th + theme(axis.text.y = element_text(colour = INK, size = 11.5), panel.grid.major.y = element_blank())
pK <- ggplot(dJ, aes(n80, lab, fill = arm)) + geom_col(width = 0.5) +
  geom_text(aes(label = n80), hjust = -0.25, size = 4.4, fontface = "bold", colour = INK) +
  scale_fill_manual(values = ARM) + scale_x_continuous(limits = c(0, 260), expand = c(0, 0)) +
  labs(title = "K   Gene-first detects an effect with 8 times fewer participants", subtitle = "At the effect observed in each arm (panel J)",
       x = "Participants needed for 80% power", y = NULL) + th + theme(axis.text.y = element_text(colour = INK, size = 11.5), panel.grid.major.y = element_blank())
# ------------------------------------------------------------------ OUTPUTS (2026-11-19, Jon): the old Figure 4 is split in two.
#   1. Longitudinal head-growth panels -> a third column of Figure 2 (panels i-k), drawn here at the scale of the Figure 2 pipeline
#      output (14 x 22 in at 150 dpi) and joined to it by F2_compose.py.  Column header "Longitudinal model", not "Model validation":
#      these children overlap the discovery data, and the frozen-model test in G2MH22q (Replication_G2MH22q_numbers.txt) did not pass.
#   2. Sleep panels (old D-G) -> new Figure 3, panels A-D.
BIGT <- theme(plot.title = element_text(face = "bold", size = 21, colour = INK), plot.subtitle = element_text(size = 16, colour = MUTE),
              axis.title = element_text(size = 19, colour = INK), axis.text = element_text(size = 15, colour = MUTE), plot.tag = element_text(size = 24, face = "bold"))
# i: the design, as a 2 x 2 schematic that fits a narrow column
T2 <- function(x, y, l, size = 5.6, face = "plain", col = INK) annotate("text", x = x, y = y, label = l, size = size, fontface = face, colour = col, lineheight = 0.95)
pA2 <- ggplot() + xlim(0, 100) + ylim(0, 62) +
  box(1, 45, 34, 60, "#e6f0fb", "#24599c") + T2(23, 56, "At a clinic visit", face = "bold") + T2(23, 44.5, "genotype, age, sex\nhead size now\nBMI now") +
  arr(46, 54, 47) + T2(50, 52.5, "next\nvisit", size = 4.4, col = MUTE) +
  box(55, 99, 34, 60, "#fdf0e3", "#b8610f") + T2(77, 56, "Outcome", face = "bold") + T2(77, 44.5, "change in head size\nby the next visit\n(Z score)") +
  arr(70, 30, 33, 28) +
  box(1, 45, 1, 27, "#f1f3f5", "#6b7785") + T2(23, 23, "In each genotype", face = "bold") + T2(23, 12, "effect of BMI\non the change;\ndo genotypes differ?") +
  arr(46, 54, 14) +
  box(55, 99, 1, 27, "#e6f5ec", "#22774c") + T2(77, 23, "Then predict", face = "bold") + T2(77, 12, "fix the model;\ntest in unseen\nchildren and sites") +
  labs(subtitle = "The model, from one visit to the next") + theme_void() + BIGT + theme(plot.subtitle = element_text(face = "bold", size = 21, colour = INK), axis.text = element_blank(), axis.title = element_blank(), panel.grid = element_blank())
pB2 <- pB + labs(title = NULL, subtitle = sprintf("Data in hand: %s carrier children,\n%s pairs of visits; one line per child", format(uniqueN(I$id), big.mark = ","), format(nrow(I), big.mark = ","))) +
  BIGT + theme(plot.subtitle = element_text(face = "bold", size = 19, colour = INK))
pB2$layers[[3]]$aes_params$size <- 5
lb2 <- copy(lb)[, lab := sprintf("%s, %d\n%+.2f per SD, P = %s", genotype, children, slope, formatC(p, format = "g", digits = 1))]
pE2 <- ggplot(EE, aes(bmi, y, colour = genotype)) + geom_hline(yintercept = 0, colour = MUTE, linewidth = 0.4) +
  geom_line(data = ln, aes(x, y), linewidth = 1.1) +
  geom_errorbar(aes(ymin = y - 1.96 * se, ymax = y + 1.96 * se), width = 0, linewidth = 0.7) + geom_point(size = 3) +
  geom_text(data = lb2, aes(x = -2.6, y = 0.68, label = lab), hjust = 0, vjust = 1, size = 4.6, fontface = "bold", lineheight = 0.9) +
  facet_wrap(~factor(genotype, c("16p11.2 del", "16p11.2 dup", "22q11.2 del", "22q11.2 dup", "All carriers")), ncol = 2) +
  scale_colour_manual(values = GENO5) + coord_cartesian(xlim = c(-2.7, 2.7), ylim = c(-0.5, 0.68)) +
  labs(subtitle = sprintf("BMI and head growth to the next visit\nGenotypes differ, P = %s; pooled, P = %s", formatC(GO$next_visit_heterogeneity_p, format = "g", digits = 1), formatC(GO$next_visit[genotype == "All carriers"]$p, format = "g", digits = 1)),
       x = "BMI at the visit (Z)", y = "Change in head size (Z)") + th + BIGT +
  theme(strip.text = element_blank(), panel.spacing = unit(1.1, "lines"), plot.subtitle = element_text(face = "bold", size = 19, colour = INK))
col3 <- (pA2 + labs(tag = "i")) / (pB2 + labs(tag = "j")) / (pE2 + labs(tag = "k")) + plot_layout(heights = c(0.2, 0.3, 0.5))
ggsave(file.path(REPO, "figures", "COMET_ASD_Figure2_col3.png"), col3, width = 7.6, height = 21.1, dpi = 150, bg = "white")
# Figure 3: sleep in both arms
fig3 <- (strip("gene", "GENE-FIRST ARM   sleep in CNV carriers") | strip("pheno", "PHENOTYPE-FIRST ARM   sleep in idiopathic autism")) /
  (pF | pG) / (pH | pI) + plot_layout(heights = c(0.1, 0.42, 0.72))
ggsave(file.path(REPO, "figures", "COMET_ASD_Figure3_sleep.png"), fig3, width = 12.5, height = 8.6, dpi = 200, bg = "white")
cat("Figure 2 column 3 and Figure 3 written\n")
