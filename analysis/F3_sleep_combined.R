# COMET-ASD sleep figure, combined (2026-11-25, Jon): the sleep-in-both-arms panels (A-D, from F3_compact.R, unchanged) plus a
# simplified wristband-validation panel (E) that replaces the separate 4-panel validation figure.  Same 7 pt text as A-D;
# the figure is inserted at full text width, so all text prints ~1.5x larger than the old wrapped figures.
# E source: figures/sleep_validation/agreement_summary.csv (cohort-level ICCs, retrained EmbracePlus model vs Dreem EEG headband,
#   same nights; vendor algorithm for comparison).  Measures shown: total sleep time, sleep efficiency, wake after sleep onset,
#   awakenings (sleep onset latency omitted for simplicity).  No new statistics.
# Devices: Dreem EEG headband (A-D, and the reference in E); EmbracePlus wristband (E).
# Output: figures/COMET_ASD_Figure3_sleep_combined.png (4.4 x 4.07 in; insert at full width, 468 pt)
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
src <- readLines(file.path(REPO, "analysis", "F3_compact.R"), encoding = "UTF-8")
eval(parse(text = src[seq_len(grep("^fig <- ", src) - 1)]))          # panels A-D exactly as in the compact figure
A <- fread(file.path(REPO, "figures", "sleep_validation", "agreement_summary.csv"))
A <- A[subgroup == "all" & window == "same window" & measure %in% c("TST", "SE", "WASO", "NAWK")]
# 2026-11-28 (Jon): grant version shows only the retrained model; the vendor-algorithm comparison is kept for the
# publication in F3_sleep_combined_with_vendor_2026-11-28.R (figure COMET_ASD_Figure4_sleep_with_vendor_comparison_2026-11-28.png).
A <- A[algorithm != "vendor"]
ML <- c(TST = "Total sleep time", SE = "Sleep efficiency", WASO = "Wake after sleep onset", NAWK = "Awakenings")
A[, `:=`(lab = factor(ML[measure], rev(ML)), grp = fifelse(algorithm == "vendor", "Wristband's own algorithm", paste0("Retrained: ", fifelse(cohort == "SSP", "Simons Sleep Project", cohort))))]
GE <- c("Retrained: G2MH" = unname(ARM["gene"]), "Retrained: Simons Sleep Project" = unname(ARM["pheno"]))
A[, grp := factor(grp, rev(names(GE)))]
keyE <- data.table(grp = factor(names(GE), levels(A$grp)), x = 1.05, y = c(3.55, 2.8),
                   txt = c("G2MH", "Simons Sleep Project"))
pE <- ggplot(A, aes(icc, lab, colour = grp)) + geom_blank() +
  annotate("rect", xmin = 0.75, xmax = 1, ymin = -Inf, ymax = Inf, fill = "#eef5ea") +
  annotate("text", x = 0.875, y = 0.32, label = "good to excellent", size = TS * 0.9, colour = "#4f7a3a") +
  geom_errorbar(aes(xmin = icc_lo, xmax = icc_hi), width = 0, linewidth = 0.55, orientation = "y", position = position_dodge(0.65)) +
  geom_point(aes(shape = grp, size = grp), position = position_dodge(0.65), fill = "white", stroke = 0.7) +
  geom_text(data = keyE, aes(x, y, label = txt), hjust = 0, size = TS, fontface = "bold", lineheight = 0.85) +
  annotate("text", x = 1.05, y = 4.3, label = "Retrained model:", hjust = 0, size = TS, colour = INK) +
  scale_colour_manual(values = GE) + scale_shape_manual(values = c("Retrained: G2MH" = 16, "Retrained: Simons Sleep Project" = 16, "Wristband's own algorithm" = 21)) +
  scale_size_manual(values = c("Retrained: G2MH" = 1.7, "Retrained: Simons Sleep Project" = 1.7, "Wristband's own algorithm" = 1.3)) +
  scale_x_continuous(breaks = c(0, 0.25, 0.5, 0.75, 1)) + coord_cartesian(xlim = c(0, 1.5), ylim = c(0.2, 4.5), clip = "off") +
  labs(title = "E  Wristband agreement with the EEG headband", x = "Agreement with EEG (ICC)", y = NULL) + th
stripN <- ggplot() + annotate("rect", xmin = 0, xmax = 1, ymin = 0, ymax = 1, fill = "#f1f3f5", colour = MUTE, linewidth = 0.4) +
  annotate("text", x = 0.5, y = 0.5, label = "Wristband validated against EEG in both arms", fontface = "bold", size = (FS + 0.5) / 2.845, colour = INK) +
  scale_x_continuous(limits = c(0, 1), expand = c(0, 0)) + scale_y_continuous(limits = c(0, 1), expand = c(0, 0)) + theme_void() + theme(plot.margin = margin(4, 2, 1, 2))
top <- (strip("gene", "Gene-first: CNV carriers") | strip("pheno", "Phenotype-first: idiopathic autism")) / (pA | pB) / (pC | pD) + plot_layout(heights = c(0.13, 0.5, 1))
fig <- wrap_elements(full = top) / wrap_elements(full = stripN) / wrap_elements(full = pE) + plot_layout(heights = c(2.65, 0.17, 1.25))
ggsave(file.path(REPO, "figures", "COMET_ASD_Figure3_sleep_combined.png"), fig, width = 4.4, height = 4.07, dpi = 600, bg = "white")
cat("combined sleep figure written\n")
