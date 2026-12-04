# COMET-ASD sleep figure as a one-row strip (2026-11-28, Jon: "Fig 5. Cut panels a and b").
# Panels: A = sleep efficiency and cognition in carriers (old C), B = sleep efficiency and adaptive function in the
# Simons Sleep Project (old D), C = wristband agreement with the EEG headband (old E).  The sleep-depth panels (old A, B)
# are dropped.  All panels are built by F3_sleep_combined.R / F3_compact.R, unchanged; no new statistics.
# Devices: Dreem EEG headband (A, B, and the reference in C); EmbracePlus wristband (C).
# Output: figures/COMET_ASD_Figure5_sleep_strip.png, 7.6 x 1.95 in; inserted at 468 pt wide, so the 7 pt text prints at 6 pt, the same size as in the previous wrapped figure.
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
src <- readLines(file.path(REPO, "analysis", "F3_sleep_combined.R"), encoding = "UTF-8")
eval(parse(text = src[seq_len(grep("^top <- ", src) - 1)]))          # pC, pD, pE, strip(), stripN exactly as in the combined figure
# Jon 2026-11-28: no "Retrained model:" label; the proposal does not compare sleep-scoring algorithms.
pE$layers <- Filter(function(l) !identical(l$aes_params$label, "Retrained model:"), pE$layers)
pA2 <- pC + labs(title = "A  Sleep efficiency and cognition")
pB2 <- pD + labs(title = "B  Sleep efficiency and adaptive function")
pC2 <- suppressMessages(pE + scale_x_continuous(breaks = c(0, 0.5, 1)) + coord_cartesian(xlim = c(0, 2.0), ylim = c(0.2, 4.5), clip = "off")) + labs(title = "C  Wristband agreement with EEG headband")
sN <- ggplot() + annotate("rect", xmin = 0, xmax = 1, ymin = 0, ymax = 1, fill = "#f1f3f5", colour = MUTE, linewidth = 0.4) +
  annotate("text", x = 0.5, y = 0.5, label = "Wristband validated in both arms", fontface = "bold", size = (FS + 0.5) / 2.845, colour = INK) +
  scale_x_continuous(limits = c(0, 1), expand = c(0, 0)) + scale_y_continuous(limits = c(0, 1), expand = c(0, 0)) + theme_void() + theme(plot.margin = margin(4, 2, 1, 2))
W <- c(1, 1.05, 1.3)
fig <- (strip("gene", "Gene-first: CNV carriers") | strip("pheno", "Phenotype-first: idiopathic autism") | sN) + plot_layout(widths = W)
fig <- fig / ((pA2 | pB2 | pC2) + plot_layout(widths = W)) + plot_layout(heights = c(0.11, 1))
ggsave(file.path(REPO, "figures", "COMET_ASD_Figure5_sleep_strip.png"), fig, width = 7.6, height = 1.95, dpi = 600, bg = "white")
cat("sleep strip written\n")
