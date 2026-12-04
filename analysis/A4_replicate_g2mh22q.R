# Replication of the frozen head-growth model (spec/primary_model_v1.json, frozen 2026-11-19, commit 58b9477)
# in the G2MH 22q11.2 clinic growth dataset received 2026-11-19.
#
# Rules fixed BEFORE looking at any result in the new data (this header was written first):
#   Data rules = those of the training pipeline (cnv-growth-bmi 07_hc_trajectories.R): age 0.1-18 y; head circumference 30-70 cm;
#     BMI 10-70; UK90 Z for head circumference, WHO (< 5 y) / WHO 2007 (5-18 y) Z for BMI; |Z| <= 5; same visit-cleaning rules;
#     consecutive visit pairs at least 0.1 y apart; BMI must be measured at the head-circumference visit.
#     EHR adaptation: height and weight are matched to the head-circumference visit by identical age (same encounter).
#   PRIMARY test: apply the frozen coefficients, no refitting, to every eligible interval of 22q11.2 deletion and duplication
#     carriers.  Pass = (1) R2 of benchmark + BMI exceeds the benchmark's with the 95% bootstrap interval of the difference
#     (children resampled, 2,000 draws) above 0, and (2) calibration slope of benchmark + BMI within 0.8-1.2.
#   SENSITIVITY 1: intervals of 0.5-3 y only (the window stated in the proposal).
#   SENSITIVITY 2: one interval per child (the first), so heavily measured children do not dominate.
#   SECONDARY (association, not the frozen model): BMI coefficient refitted in the new data alone, same covariates,
#     child random intercept.
#   # null model: none; fixed-coefficient prediction in independent children, with a child-level bootstrap for the interval.
# Participant-level data stay in Dropbox / Expanse; this script writes aggregate numbers only.
suppressPackageStartupMessages({ library(data.table); library(openxlsx); library(splines); library(jsonlite); library(lmerTest) })
.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths())); suppressPackageStartupMessages(library(childsds))
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
PRIV <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH_data"
XL <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/G2MH/NetworkPaper/AnalysisByMolly/Clinical/Growth Dataset for Sebat.xlsx"
set.seed(20261119)
log <- list()
ix <- as.data.table(read.xlsx(XL, sheet = "Index")); setnames(ix, c("id", "type", "brk", "nonlcr", "sex", "asd", "age_now", "n_ht", "n_wt", "n_ofc"))
rd <- function(s) { x <- as.data.table(read.xlsx(XL, sheet = s)); setnames(x, c("id", "age", "label", "value", "unit")); x }
ofc <- rd("OFC"); ht <- rd("Height"); wt <- rd("Weight")
cat("Index:", nrow(ix), "people\n"); print(ix[, .N, by = type]); print(ix[, .N, by = sex])
cat("units: OFC", unique(ofc$unit), "| height", unique(ht$unit), "| weight", unique(wt$unit), "\n")
log$index <- ix[, .N, by = .(type, sex)]
# ---- visits: head circumference with height and weight from the same encounter (identical age)
key <- function(x) x[, .(value = mean(value)), by = .(id, age = round(age, 5))]
v <- merge(key(ofc)[, .(id, age, hc = value)], key(ht)[, .(id, age, h = value)], by = c("id", "age"), all.x = TRUE)
v <- merge(v, key(wt)[, .(id, age, w = value)], by = c("id", "age"), all.x = TRUE)
v <- merge(v, ix[, .(id, type, brk = ifelse(is.na(brk), "unknown", brk), sex = tolower(sex))], by = "id")
log$n0 <- c(hc_visits = nrow(v), children = uniqueN(v$id), with_height_weight = v[!is.na(h) & !is.na(w), .N])
v <- v[type %in% c("Deletion", "Duplication") & sex %in% c("male", "female") & age >= 0.1 & age < 18]
v[, locus := ifelse(type == "Deletion", "22q11.2 del", "22q11.2 dup")]
v[, bmi := w / (h / 100)^2]
v[!is.na(hc) & (hc < 30 | hc > 70), hc := NA_real_]; v[!is.na(bmi) & (bmi < 10 | bmi > 70), bmi := NA_real_]; v <- v[!is.na(hc)]
v[, hcz := sds(hc, age = age, sex = sex, male = "male", female = "female", item = "hc", ref = uk1990.ref)]
v[, bmiz := NA_real_]
v[age < 5 & !is.na(bmi), bmiz := sds(bmi, age = age, sex = sex, male = "male", female = "female", item = "bmi", ref = who.ref)]
v[age >= 5 & !is.na(bmi), bmiz := sds(bmi, age = age, sex = sex, male = "male", female = "female", item = "bmi", ref = who2007.ref)]
v <- v[!is.na(hcz) & abs(hcz) <= 5][order(id, age)]; v[!is.na(bmiz) & abs(bmiz) > 5, bmiz := NA_real_]
# ---- cleaning, as in 07_hc_trajectories.R
keep <- logical(nrow(v))
for (ii in split(seq_len(nrow(v)), v$id)) { last <- ii[1]; keep[last] <- TRUE
  for (i in ii[-1]) { dt <- v$age[i] - v$age[last]; dh <- v$hc[i] - v$hc[last]; dz <- v$hcz[i] - v$hcz[last]
    bad <- dt < ifelse(v$age[i] < 2, 0.04, 0.25) || (abs(dh) < 0.05 && dt >= 0.1 && v$age[i] < 3) || dh < -1.5 || (v$age[i] > 1 && dh / dt > 15) || abs(dz) > 2.5
    if (!bad) { keep[i] <- TRUE; last <- i } } }
log$cleaning <- c(visits_before = nrow(v), kept = sum(keep)); v <- v[keep]
# ---- intervals (BMI at the first visit of the pair), as in the training data
iv <- v[!is.na(bmiz)][order(id, age)][, .(age0 = head(age, -1), dt = diff(age), Z0 = head(hcz, -1), dZ = diff(hcz), B0 = head(bmiz, -1),
                                         sex = sex[1], locus = locus[1], brk = brk[1]), by = id][dt >= 0.1]
log$intervals <- iv[, .(children = uniqueN(id), intervals = .N, median_dt = round(median(dt), 2), median_age0 = round(median(age0), 2), max_age0 = round(max(age0), 1)), by = locus]
cat("\nEligible intervals:\n"); print(log$intervals); print(summary(iv$age0)); print(summary(iv$dt))
# ---- frozen model
S <- fromJSON(file.path(REPO, "spec", "primary_model_v1.json"))$models[["Head circumference"]]
pred <- function(d, co) { co <- unlist(co); a <- ns(d$age0, knots = S$spline$knots, Boundary.knots = S$spline$boundary_knots)
  g <- function(nm) if (nm %in% names(co)) co[[nm]] else 0
  p <- g("(Intercept)") + g("Z0") * d$Z0 + g("dt") * d$dt + g("sexmale") * (d$sex == "male") + a %*% c(g("a1"), g("a2"), g("a3"))
  for (L in unique(d$locus)) p <- p + g(paste0("locus", L)) * (d$locus == L)
  if ("B0" %in% names(co)) p <- p + g("B0") * d$B0
  as.numeric(p) }
cat("\nfrozen coefficient names:", names(unlist(S$benchmark_plus_bmi)), "\n")
r2 <- function(y, p) 1 - sum((y - p)^2) / sum((y - mean(y))^2)
test <- function(d, label, B = 2000) {
  d <- copy(d)[, `:=`(p0 = pred(d, S$benchmark), p1 = pred(d, S$benchmark_plus_bmi))]
  ids <- unique(d$id); spl <- split(seq_len(nrow(d)), d$id)
  bs <- replicate(B, { k <- unlist(spl[sample(ids, replace = TRUE)], use.names = FALSE); x <- d[k]
    c(r2(x$dZ, x$p1) - r2(x$dZ, x$p0), coef(lm(dZ ~ p1, x))[2], sum((x$dZ - x$p0)^2) - sum((x$dZ - x$p1)^2)) })
  data.table(test = label, children = length(ids), intervals = nrow(d), r2_benchmark = r2(d$dZ, d$p0), r2_bmi = r2(d$dZ, d$p1),
             gain = r2(d$dZ, d$p1) - r2(d$dZ, d$p0), gain_lo = quantile(bs[1, ], 0.025), gain_hi = quantile(bs[1, ], 0.975),
             p_boot_gain_le0 = mean(bs[1, ] <= 0), cal_slope = coef(lm(dZ ~ p1, d))[2], cal_lo = quantile(bs[2, ], 0.025), cal_hi = quantile(bs[2, ], 0.975),
             rmse_benchmark = sqrt(mean((d$dZ - d$p0)^2)), rmse_bmi = sqrt(mean((d$dZ - d$p1)^2)))
}
res <- rbind(test(iv, "PRIMARY: all eligible intervals"),
             test(iv[dt >= 0.5 & dt <= 3], "SENS 1: intervals 0.5-3 y"),
             test(iv[, .SD[1], by = id], "SENS 2: first interval per child"),
             test(iv[locus == "22q11.2 del"], "22q11.2 deletion only"))
if (iv[locus == "22q11.2 dup", uniqueN(id)] >= 20) res <- rbind(res, test(iv[locus == "22q11.2 dup"], "22q11.2 duplication only"))
# POST HOC (J. Sebat, 2026-11-19, after the results above were seen): restrict G2MH22q to the standard LCR22A-D CNV.
# The dataset mixes breakpoint classes (A-D, A-B, B-D, C-D, distal, FISH only); A-D is the recurrent 3 Mb CNV studied elsewhere.
res <- rbind(res, test(iv[brk == "A-D"], "POST HOC: A-D only (del + dup)"), test(iv[brk == "A-D" & locus == "22q11.2 del"], "POST HOC: A-D deletion"),
             test(iv[brk == "A-D" & locus == "22q11.2 dup"], "POST HOC: A-D duplication"))
log$breakpoints_all_carriers <- dcast(ix[, .N, by = .(brk = ifelse(is.na(brk), "unknown", brk), type)], brk ~ type, value.var = "N", fill = 0)[order(-Deletion)]
log$intervals_by_breakpoint <- iv[, .(children = uniqueN(id), intervals = .N), by = .(locus, brk)][order(locus, -children)]
ad <- ix[brk == "A-D", id]
log$AD_measurements <- c(carriers = length(ad), heights = ht[id %in% ad, .N], weights = wt[id %in% ad, .N], head_circumferences = ofc[id %in% ad, .N])
cat("\n================ FROZEN-MODEL TEST ================\n"); print(res, digits = 3)
res[, pass := gain_lo > 0 & cal_slope >= 0.8 & cal_slope <= 1.2]; print(res[, .(test, gain = round(gain, 4), gain_lo = round(gain_lo, 4), cal_slope = round(cal_slope, 2), pass)])
# ---- secondary: association refitted in the new data
iv[, `:=`(sex = factor(sex), locus = factor(locus))]
fm <- lmer(as.formula(paste("dZ ~ Z0 + dt + sex +", if (nlevels(iv$locus) > 1) "locus +" else "", "ns(age0, 3) + B0 + (1 | id)")), iv)
sec <- as.data.table(coef(summary(fm)), keep.rownames = "term")[term == "B0"]
cat("\nSECONDARY, BMI coefficient refitted in G2MH22q alone:\n"); print(sec, digits = 3)
saveRDS(list(iv = iv, v = v, res = res, sec = sec, log = log), file.path(PRIV, "g2mh22q_replication_panels.rds"))
sink(file.path(REPO, "figures", "Replication_G2MH22q_numbers.txt"))
cat("Replication of the frozen head-growth model (primary_model_v1, frozen 2026-11-19) in the G2MH 22q11.2 clinic growth dataset.\nBuilt", format(Sys.Date()), "by analysis/A4_replicate_g2mh22q.R. Aggregate numbers only.\n\n")
for (nm in names(log)) { cat("==", nm, "\n"); print(log[[nm]]); cat("\n") }
cat("== frozen-model test\n"); print(res, digits = 3); cat("\n== secondary: BMI coefficient refitted in G2MH22q alone\n"); print(sec, digits = 3)
sink()
