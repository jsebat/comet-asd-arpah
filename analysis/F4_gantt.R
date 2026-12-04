# COMET-ASD project timeline (Gantt chart), 2026-11-20 (Jon).  A chart that runs across the 46-month project, alongside
# the gate table.  Black background, white text.
#   Top band: the ARPA-H TA1 targets (Amendment 3), in gold, in two stacks (months 3-12, 18-46); a grey line rises from each
#             target to its due month and on down to the bar(s) that deliver it (gold diamonds).
#   Chart:    the activities of each of the four steps (shared by all four aims/schemes) as bars, each with one white label inside or beside the bar; the data
#             used by each step are in parentheses after the step title.
#   Bottom:   the yearly measurement-gap statement to TA4 (gold triangles).
# Sources: the four aims and the Milestones paragraph of the Solution Summary; targets from the TA1 metrics table of the
# SPECTRA ISO (Amendment 3, p. 16), worded as in the Solution Summary gate table.  No data; schedule only.
# Output: figures/COMET_ASD_Figure4_timeline.png (6.67 x 4.1 in; insert at 480 x 295 pt)
suppressPackageStartupMessages({ library(data.table); library(ggplot2) })
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
INK <- "white"; GOLD <- "#ffd24a"; LEAD <- "#8a8f96"; FS <- 7; TS <- FS / 2.845; TL <- TS * 0.93; END <- 46
AIMC <- c("1" = "#2f8fb0", "2" = "#8466d6", "3" = "#2fa468", "4" = "#cf5f43")
# where = "in": label inside the bar; "right": label to the right of the bar.  due = month(s) of the ARPA-H target it delivers
A <- function(aim, lab, a, b, where, due = NULL) data.table(aim = aim, lab = lab, a = a, b = b, where = where, due = list(due))
act <- rbindlist(list(
  A("1", "Data access and balance table",              0,  3,  "right", 3),
  A("1", "Aim 1 scheme: Epilepsy",                     0,  6,  "right", 6),   # 2026-11-25 (Jon): aims = schemes; bars = steps
  A("1", "Aim 2 scheme: Sleep",                        0,  6,  "right", 6),
  A("1", "Aim 3 scheme: Metabolism and growth",        0,  6,  "right", 6),
  A("1", "Aim 4 scheme: Early development",           0,  6,  "right", 6),
  A("1", "Markers for 5 or more trajectories",      3,  6,  "right", 6),
  A("1", "Held-out validation of 3 markers",       6,  12, "right", 12),
  A("2", "Clinical-note extraction at all sites",      3,  18, "in"),
  A("2", "Sleep, activity: ABCD, 23andMe",             6,  18, "in", 18),
  A("2", "New schemes (medications, exposures): 1 more every 6 months", 18, END, "in"),
  A("2", "Released code and held-out data",            18, 24, "right", 24),
  A("3", "Prospective study: enrollment and baseline", 6,  12, "right"),
  A("3", "Prospective study: 12-month follow-up",      12, 24, "in", 24),
  A("3", "Validation of interaction sets",             24, END, "in", 36),
  A("4", "Within-person change after exposures",       12, 36, "in"),
  A("4", "Target-trial emulation",                     24, END, "in", END),
  A("4", "Strata ready for TA3",                       36, END, "in")))
hdr <- data.table(aim = c("1", "2", "3", "4"), lab = c("Step 1. Define trajectories from data in hand", "Step 2. Discover factors at scale",
                  "Step 3. Collect longitudinal data and validate", "Step 4. Test whether changing a factor changes the trajectory"))
hdr[, src := c("G2MH, ADSI, EHR", "EHR, Birth Cohorts, Population Cohorts", "Validation sample", "EHR, Validation sample")]
hdr[, labp := sprintf('bold("%s")*plain("  (%s)")', lab, src)]
rows <- rbindlist(lapply(c("1", "2", "3", "4"), function(k) rbind(cbind(hdr[aim == k, .(aim, lab)], type = "hdr"), cbind(act[aim == k, .(aim, lab)], type = "act"))))
rows <- merge(rows, hdr[, .(lab, labp)], by = "lab", all.x = TRUE, sort = FALSE)
rows <- rbind(rows, data.table(aim = NA, lab = "ta4", type = "ta4"), fill = TRUE); rows[, y := rev(seq_len(.N))]; top <- max(rows$y)
act <- merge(act, rows[type == "act", .(lab, y)], by = "lab")
# the milestone ("Month 3", "Year 2", "Every year") is bold, the rest of the label plain (plotmath)
pm <- function(s) vapply(s, function(x) { m <- regexpr("(Month [0-9]+|Year [0-9]|Every year)", x)
  if (m < 0) return(sprintf('plain("%s")', x)); e <- m + attr(m, "match.length")
  sprintf('plain("%s")*bold("%s")*plain("%s")', substr(x, 1, m - 1), substr(x, m, e - 1), substr(x, e, nchar(x))) }, "", USE.NAMES = FALSE)
dia <- act[lengths(due) > 0, .(m = unlist(due)), by = y]
# ARPA-H targets (2026-11-21, Jon: stack them as in the Engchuan et al. CNV figure, in two stacks, with a line going up to each label).
#   Left stack = months 3-12, right stack = months 18-46; within a stack the labels step down a row at a time, and the text is
#   wrapped so that no line rising to a label below crosses a label above.  row 1 = top; h = side of the line the text sits on.
#   (2026-11-21, Jon: each time point is a bold header with its targets as bullets below; no item wraps past two lines.)
#   Each item is a character vector of its lines; the bullet goes on the first line, later lines are indented.
T <- function(m, row, h, head, ...) { it <- list(...)
  l <- c(head, unlist(lapply(it, function(x) c(paste0("● ", toupper(substr(x[1], 1, 1)), substr(x[1], 2, nchar(x[1]))), if (length(x) > 1) paste0("   ", x[-1])))))
  data.table(m = m, row = row + seq_along(l) - 1, h = h, first = seq_along(l) == 1, lab = l) }
tg <- rbindlist(list(
  T(3,   1,     0, "Month 3",  "access to balanced datasets"),
  T(6,   3.35,  0, "Month 6",  c("3 schemes, each with 3 or more", "trajectories, vs. matched non-autistic people"),
                               "markers or targets for 5 or more trajectories"),
  T(12,  7.7,   0, "Month 12", c("3 or more", "markers validated")),
  T(18,  7.7,   0, "Month 18", "expanded scheme, then 1 more every 6 months"),
  T(24,  10.05, 0, "Year 2",   "independent reproduction", c("5 refined marker sets,", "then 1 more each year")),
  T(36,  3.35,  1, "Year 3",   "2 validated interaction sets"),
  T(END, 1,     1, "Year 4",   "1 more interaction set")))
NR <- max(tg$row); RS <- 0.62
TOP0 <- top - 3   # three rows added 2026-11-21 (4 trajectory schemes in place of 1 bar)
YA <- top + 0.62                                   # month numbers
tg[, y := YA + 0.95 + (NR - row) * RS]             # rows above the month numbers
tg <- merge(tg, dia[, .(ylow = min(y)), by = m], by = "m")
yt <- rows[type == "ta4", y]; MB <- c(0, 6, 12, 18, 24, 30, 36, 42, END); yn <- act[a == 18 & b == END, y]; YT <- max(tg$y) + 1.05
p <- ggplot() +
  annotate("rect", xmin = c(12, 36), xmax = c(24, END), ymin = 0.45, ymax = top + 0.55, fill = "#1c1c1c", colour = NA) +
  annotate("segment", x = MB, xend = MB, y = 0.45, yend = top + 0.55, colour = "#333333", linewidth = 0.2) +
  geom_segment(data = tg[, .(ylow = min(ylow), ytop = max(y) + 0.22), by = m], aes(x = m, xend = m, y = ylow, yend = ytop), colour = LEAD, linewidth = 0.3) +   # leader lines
  geom_rect(data = act, aes(xmin = a, xmax = b, ymin = y - 0.34, ymax = y + 0.34, fill = aim), colour = NA) +
  annotate("segment", x = seq(24, 42, 6), xend = seq(24, 42, 6), y = yn - 0.34, yend = yn + 0.34, colour = "black", linewidth = 0.5) +   # six-month blocks
  geom_text(data = act[where == "in"], aes(x = a + 0.4, y = y, label = lab), hjust = 0, size = TL, colour = "white") +
  geom_label(data = act[where == "right"], aes(x = b + 0.75, y = y, label = lab), hjust = 0, size = TL, colour = INK, fill = "black", label.size = 0, label.padding = unit(1, "pt")) +
  geom_label(data = rows[type == "hdr"], aes(x = 0, y = y, label = labp), colour = "white", fill = "black", hjust = 0, size = TS, parse = TRUE, label.size = 0, label.padding = unit(0.5, "pt")) +
  geom_point(data = dia, aes(m, y), shape = 23, size = 1.5, fill = GOLD, colour = "black", stroke = 0.5) +
  geom_point(data = data.table(x = c(12, 24, 36, END)), aes(x, yt), shape = 25, size = 1.4, fill = GOLD, colour = GOLD) +
  annotate("text", x = 0, y = yt, label = pm("Every year: measurement gaps for TA4"), hjust = 0, size = TL, colour = GOLD, parse = TRUE) +
  annotate("text", x = c(6, 18, 30, 41), y = 0.02, label = paste("Year", 1:4), size = TS * 0.9, colour = "white", vjust = 1) +
  annotate("segment", x = 0, xend = END, y = 0.45, yend = 0.45, colour = "#b8c0c8", linewidth = 0.3) +
  geom_label(data = data.table(x = MB), aes(x, YA + 0.25, label = x), size = TS * 0.9, colour = "white", fill = "black", label.size = 0, label.padding = unit(0.6, "pt")) +
  geom_text(data = tg, aes(x = m + ifelse(h == 1, -0.35, 0.35), y = y, label = pm(lab), hjust = h), size = TS * 0.88, colour = GOLD, parse = TRUE) +
  annotate("text", x = -0.2, y = YT, label = "ARPA-H targets (Amendment 3), by month of project", hjust = 0, size = TS, fontface = "bold", colour = GOLD) +
  scale_fill_manual(values = AIMC) + scale_y_continuous(expand = c(0, 0)) + scale_x_continuous(expand = c(0, 0)) +
  coord_cartesian(xlim = c(-0.4, END + 0.7), ylim = c(-0.75, YT + 0.6), clip = "off") + theme_void() +
  theme(legend.position = "none", plot.margin = margin(4, 5, 3, 5), plot.background = element_rect(fill = "black", colour = NA))
HF <- 4.1 * (YT + 1.35) / (TOP0 + 7.97)   # constant bar scale: the 4.1-in version had TOP0 rows and a y range of TOP0 + 7.97
ggsave(file.path(REPO, "figures", "COMET_ASD_Figure4_timeline.png"), p, width = 6.67, height = HF, dpi = 500, bg = "black")
cat("timeline written\n")
