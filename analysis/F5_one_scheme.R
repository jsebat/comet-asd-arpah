# COMET-ASD Figure 5 (2026-11-26, Jon): the life cycle of ONE trajectory scheme; every aim (scheme) follows the same timeline,
# so schemes are not drawn separately.  Replaces the aim/step Gantt (F4_gantt.R).  Black background, white text, ARPA-H TA1
# gates as gold diamonds with gold labels (what is delivered, and to which TA).  Schedule only, no data.
# Step names follow Section 3.1: 1 build from data in hand; 2 expand and extend; 3 prospective sampling of existing cohorts;
# 4 causal inference from existing data (TA1's causal-inference mandate; TA3 receives the candidate targets, it does not run them).
# Output: figures/COMET_ASD_Figure5_one_scheme.png (6.67 in wide)
suppressPackageStartupMessages({ library(data.table); library(ggplot2) })
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
INK <- "white"; GOLD <- "#ffd24a"; FS <- 7.5; TS <- FS / 2.845; END <- 46
SC <- c("1" = "#2f8fb0", "2" = "#8466d6", "3" = "#2fa468", "4" = "#cf5f43")
hdr <- data.table(step = c("1", "2", "3", "4"),
  lab = c("Step 1. Build the scheme from data in hand", "Step 2. Expand and extend the scheme",
          "Step 3. Prospective sampling of existing cohorts", "Step 4. Causal inference from existing data"))
# where: "in" = label inside the bar, "right" = to the right of the bar
A <- function(step, lab, a, b, where) data.table(step = step, lab = lab, a = a, b = b, where = where)
act <- rbindlist(list(
  A("1", "Data access and balance table", 0, 3, "right"),
  A("1", "3+ trajectories and markers", 0, 6, "right"),
  A("1", "Markers validated in held-out data", 6, 12, "right"),
  A("2", "New data: EHR extraction, wearables, adult outcomes", 3, 30, "in"),
  A("2", "Expanded scheme every 6 months, to TA2", 18, END, "in"),
  A("2", "Code released", 18, 24, "right"),
  A("3", "Prospective sampling from our gene-first and EHR cohorts", 12, 36, "in"),   # Jon 2026-12-01: not a new cohort; no SPARK
  A("3", "Follow-up: fixed predictions checked", 18, END, "in"),
  A("4", "Within-person, sibling, target-trial, MR", 12, END, "in"),
  A("4", "Strata to TA3", 36, END, "in")))
rows <- rbindlist(lapply(c("1", "2", "3", "4"), function(k) rbind(data.table(step = k, lab = hdr[step == k, lab], type = "hdr"),
                                                                   act[step == k, .(step, lab, type = "act")])))
rows <- rbind(rows, data.table(step = NA, lab = "ta4", type = "ta4")); rows[, y := rev(seq_len(.N))]; top <- max(rows$y)
act <- merge(act, rows[type == "act", .(lab, y)], by = "lab")
# gates: diamond at month m on the row of activity `on`; gold label to the right (h = 0) or left (h = 1) of the diamond
G <- function(m, on, txt, x) data.table(m = m, on = on, txt = txt, x = x)
gates <- rbindlist(list(
  G(3,  "Data access and balance table", "Month 3: balanced datasets", 15.5),
  G(6,  "3+ trajectories and markers", "Month 6: schemes and markers to TA2 and TA3", 17.5),
  G(12, "Markers validated in held-out data", "Month 12: 3+ markers validated", 26),
  G(24, "Code released", "Year 2: independent reproduction", 30),
  G(36, "Follow-up: fixed predictions checked", "Years 3–4: interaction sets", 36.8),
  G(END, "Follow-up: fixed predictions checked", NA, NA),
  G(END, "Strata to TA3", NA, NA)))
gates <- merge(gates, act[, .(on = lab, y)], by = "on")
rf <- c(18, 24, 30, 36, 42, END)                                 # expanded scheme releases (to TA2)
yr <- act[lab == "Expanded scheme every 6 months, to TA2", y]; stopifnot(length(yr) == 1)
yt <- rows[type == "ta4", y]; MB <- c(0, 6, 12, 18, 24, 30, 36, 42, END)
p <- ggplot() +
  annotate("rect", xmin = c(12, 36), xmax = c(24, END), ymin = 0.45, ymax = top + 0.55, fill = "#1c1c1c", colour = NA) +
  annotate("segment", x = MB, xend = MB, y = 0.45, yend = top + 0.55, colour = "#333333", linewidth = 0.2) +
  geom_rect(data = act, aes(xmin = a, xmax = b, ymin = y - 0.34, ymax = y + 0.34, fill = step), colour = NA) +
  geom_text(data = act[where == "in"], aes(x = a + 0.4, y = y, label = lab), hjust = 0, size = TS, colour = "white") +
  geom_text(data = act[where == "right"], aes(x = b + 0.6, y = y, label = lab), hjust = 0, size = TS, colour = INK) +
  geom_text(data = rows[type == "hdr"], aes(x = 0, y = y, label = lab), colour = "white", hjust = 0, size = TS * 1.05, fontface = "bold") +
  geom_point(data = data.table(x = rf, y = yr + 0.34), aes(x, y), shape = 23, size = 1.6, fill = GOLD, colour = "black", stroke = 0.4) +
  geom_point(data = gates, aes(m, y), shape = 23, size = 1.8, fill = GOLD, colour = "black", stroke = 0.5) +
  geom_label(data = gates[!is.na(txt)], aes(x = x, y = y, label = txt), hjust = 0, size = TS * 0.95, colour = GOLD, fill = "black", fontface = "bold", label.size = 0, label.padding = unit(1, "pt")) +
  geom_point(data = data.table(x = c(12, 24, 36, END)), aes(x, yt), shape = 25, size = 1.6, fill = GOLD, colour = GOLD) +
  annotate("text", x = 0, y = yt, label = "Gaps to TA4, yearly", hjust = 0, size = TS, colour = GOLD, fontface = "bold") +
  annotate("text", x = c(6, 18, 30, 41), y = 0.05, label = paste("Year", 1:4), size = TS, colour = "white", vjust = 1) +
  annotate("segment", x = 0, xend = END, y = 0.45, yend = 0.45, colour = "#b8c0c8", linewidth = 0.3) +
  annotate("text", x = MB, y = top + 0.95, label = MB, size = TS * 0.9, colour = "white") +
  annotate("text", x = -0.2, y = top + 1.85, label = "One trajectory scheme, by month of project (each of Aims 1\u20134 follows this timeline)",
           hjust = 0, size = TS * 1.05, fontface = "bold", colour = GOLD) +
  scale_fill_manual(values = SC) + scale_y_continuous(expand = c(0, 0)) + scale_x_continuous(expand = c(0, 0)) +
  coord_cartesian(xlim = c(-0.4, END + 0.7), ylim = c(-0.7, top + 2.4), clip = "off") + theme_void() +
  theme(legend.position = "none", plot.margin = margin(4, 5, 3, 5), plot.background = element_rect(fill = "black", colour = NA))
ggsave(file.path(REPO, "figures", "COMET_ASD_Figure5_one_scheme.png"), p, width = 6.67, height = 0.215 * (top + 3.1), dpi = 500, bg = "black")
cat("Figure 5 written\n")
