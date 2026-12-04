# COMET-ASD worked example (solution summary, Section 3.1, Figure 4): the primary longitudinal model run on day-one data.
#
# Growth (gene-first): CNV-carrier children with repeated height, cleaned visits of SVIP, Searchlight and Cardiff
#   (cnv-growth-bmi 00_helpers.R: long_data("HEIGHT")).
#   Frozen design: index visit = first visit at 4-9 y with BMI; predictors = data up to the index visit;
#   outcome = height Z at the visit nearest to index + 24 months, within 12-36 months.
#   Models (outcome: height Z at follow-up):
#     benchmark  Z0 + age at index + sex + interval + number of prior visits
#     + genotype
#     + BMI                (BMI Z at index)
#     + BMI x genotype     (BMI slope allowed to differ by genotype)
#   Internal validation: 10-fold cross-validation repeated 200 times, and leave-one-cohort-out.
#   Metric: share of the variance in the change of height Z (follow-up minus index) explained out of sample,
#           and the calibration slope (observed change on predicted change).
#   # null model: none here. This is an out-of-sample prediction comparison against the benchmark model; the
#   # BMI x genotype coefficient test is the model's own Wald test.
#
# Sleep (gene-first): Dreem headband EEG nights (sleep_arch_cnv pipeline, QC-passed), BMI from the G2MH Feb 2026 release.
#   Model: NREM depth index (or total sleep time) per night ~ log BMI + genotype + ns(age, 3) + sex + (1 | participant).
#
# Participant-level inputs stay in the lab Dropbox; this script writes aggregate numbers and a panel-data RDS
# (participant-level, kept outside the repository).
suppressPackageStartupMessages({ library(data.table); library(lmerTest); library(splines) })
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
PRIV <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH_data"   # participant-level, not in git
dir.create(PRIV, showWarnings = FALSE)
source("C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/cnv-growth-bmi_master/00_helpers.R")
set.seed(20261119)
out <- list()
num <- function(x) suppressWarnings(as.numeric(x))

# ------------------------------------------------------------------ growth: frozen design
d <- long_data("HEIGHT")
idx <- d[age >= 4 & age < 10][order(id, age)][, .SD[1], by = id][, .(id, t0 = age, Z0 = Z, B0 = BMI)]
npr <- merge(d, idx, by = "id")[age < t0, .(nprior = .N), by = id]
f <- merge(d, idx, by = "id")[age >= t0 + 1 & age <= t0 + 3]
f[, gap := abs(age - t0 - 2)]
f <- f[order(id, gap)][, .SD[1], by = id]
f <- merge(f, npr, by = "id", all.x = TRUE)[is.na(nprior), nprior := 0L]
f[, `:=`(Z1 = Z, dt = age - t0, dZ = Z - Z0, sex = factor(sex), cohort = factor(cohort))]
f[, geno := factor(ifelse(locus == "22q11.2 dup", "22q11.2 del/dup", ifelse(locus == "22q11.2 del", "22q11.2 del/dup", as.character(locus))),
                   c("16p11.2 del", "16p11.2 dup", "22q11.2 del/dup"))]   # 22q11.2 dup has too few children for its own slope
f[, locus := droplevels(locus)]
out$n_height <- f[, .N, by = .(locus, cohort)][order(locus, cohort)]
cat("growth sample:", nrow(f), "children\n"); print(dcast(out$n_height, locus ~ cohort, value.var = "N", fill = 0))
visits <- merge(d, f[, .(id, t0, t1 = age, geno)], by = "id")[, .(id, age, t0, t1, geno, Z)]

FORM <- list(benchmark = Z1 ~ Z0 + t0 + sex + dt + nprior,
             `+ genotype` = Z1 ~ Z0 + t0 + sex + dt + nprior + geno,
             `+ BMI` = Z1 ~ Z0 + t0 + sex + dt + nprior + geno + B0,
             `+ BMI x genotype` = Z1 ~ Z0 + t0 + sex + dt + nprior + geno * B0)
full <- lm(FORM[[4]], f)
out$coef_full <- as.data.table(coef(summary(full)), keep.rownames = "term")
out$anova_bmi <- anova(lm(FORM[[2]], f), lm(FORM[[3]], f), full)
print(out$coef_full, digits = 3); print(out$anova_bmi)
# BMI slope within each genotype (change in follow-up height Z per 1 SD of BMI Z at index)
out$slopes <- rbindlist(lapply(levels(f$geno), function(g) {
  m <- lm(Z1 ~ Z0 + t0 + sex + dt + nprior + B0, f[geno == g]); co <- coef(summary(m))["B0", ]
  data.table(geno = g, n = f[geno == g, .N], beta = co[1], se = co[2], p = co[4]) }))
print(out$slopes, digits = 3)

r2_change <- function(obs1, pred1, z0) { dz <- obs1 - z0; 1 - sum((obs1 - pred1)^2) / sum((dz - mean(dz))^2) }
cv_once <- function(fold) {
  pr <- sapply(FORM, function(fm) { p <- numeric(nrow(f)); for (k in unique(fold)) p[fold == k] <- predict(lm(fm, f[fold != k]), f[fold == k]); p })
  apply(pr, 2, function(p) r2_change(f$Z1, p, f$Z0))
}
cvr <- t(replicate(200, cv_once(sample(rep(1:10, length.out = nrow(f))))))
out$cv <- data.table(model = names(FORM), r2 = colMeans(cvr), lo = apply(cvr, 2, quantile, 0.025), hi = apply(cvr, 2, quantile, 0.975))
out$cv_gain <- quantile(cvr[, 4] - cvr[, 1], c(0.025, 0.5, 0.975))
print(out$cv, digits = 3); print(out$cv_gain)
# leave-one-cohort-out predictions (held-out cohort never seen by the model)
loco <- rbindlist(lapply(levels(f$cohort), function(co) {
  tr <- f[cohort != co]; te <- f[cohort == co]
  ok <- te$geno %in% unique(tr$geno)
  rbindlist(lapply(names(FORM), function(nm) data.table(id = te$id[ok], cohort = co, model = nm, geno = te$geno[ok], Z0 = te$Z0[ok], Z1 = te$Z1[ok],
                                                         pred = predict(lm(FORM[[nm]], tr), te[ok]))))
}))
out$loco <- loco[, .(n = .N, r2 = r2_change(Z1, pred, Z0), rmse = sqrt(mean((Z1 - pred)^2)),
                     cal_slope = coef(lm(I(Z1 - Z0) ~ I(pred - Z0)))[2]), by = .(model, cohort)]
out$loco_all <- loco[, .(n = .N, r2 = r2_change(Z1, pred, Z0), rmse = sqrt(mean((Z1 - pred)^2)),
                         cal_slope = coef(lm(I(Z1 - Z0) ~ I(pred - Z0)))[2]), by = model]
print(out$loco, digits = 3); print(out$loco_all, digits = 3)


# ------------------------------------------------------------------ growth: landmark (every-visit) design, as in the BMI-modifier paper
# Every visit is an index visit; the outcome is the change in Z to the next visit (cnv-growth-bmi 05, 07, 11).
# Benchmark: change ~ Z at the visit + interval + sex + genotype + cohort + s(age).  Test: + BMI Z at the visit.
# Cross-validation is grouped by child (all intervals of a child are held out together), 10 folds x 100 repeats.
suppressPackageStartupMessages(library(mgcv))
ivh <- intervals(d)[, outcome := "Height"]
hcv <- readRDS(file.path(DATA, "hc_visits.rds"))
ivc <- hcv[!is.na(bmiz)][order(id, age)][, .(age0 = head(age, -1), dt = diff(age), Z0 = head(hcz, -1), dZ = diff(hcz), B0 = head(bmiz, -1),
                                            sex = sex[1], locus = locus[1], cohort = cohort[1]), by = id][dt >= 0.1][, outcome := "Head circumference"]
iv <- rbind(ivh[, names(ivc), with = FALSE], ivc)
iv[, `:=`(sex = factor(sex), locus = factor(locus), cohort = factor(cohort))]
LM <- list(benchmark = dZ ~ Z0 + dt + sex + locus + cohort + ns(age0, 3),
           `+ BMI` = dZ ~ Z0 + dt + sex + locus + cohort + ns(age0, 3) + B0,
           `+ BMI x genotype` = dZ ~ Z0 + dt + sex + locus + cohort + ns(age0, 3) + B0 * locus)
lm_cv <- function(x, reps = 100) {
  x <- droplevels(copy(x)); ids <- unique(x$id)
  t(replicate(reps, { fo <- setNames(sample(rep(1:10, length.out = length(ids))), ids)[x$id]
    sapply(LM, function(fm) { p <- numeric(nrow(x))
      for (k in 1:10) p[fo == k] <- suppressWarnings(predict(lm(fm, x[fo != k]), x[fo == k]))
      1 - sum((x$dZ - p)^2) / sum((x$dZ - mean(x$dZ))^2) }) }))
}
out$landmark_n <- iv[, .(children = uniqueN(id), intervals = .N, median_interval_y = median(dt)), by = .(outcome, locus)]
print(out$landmark_n)
lcv <- list()
for (o in c("Height", "Head circumference")) {
  x <- iv[outcome == o]; r <- lm_cv(x); lcv[[o]] <- r
  co <- coef(summary(lmer(dZ ~ Z0 + dt + sex + locus + cohort + ns(age0, 3) + B0 + (1 | id), x)))["B0", ]
  out[[paste0("landmark_", o)]] <- data.table(outcome = o, model = names(LM), cv_r2 = colMeans(r), lo = apply(r, 2, quantile, 0.025), hi = apply(r, 2, quantile, 0.975),
                                               gain_vs_benchmark = colMeans(r - r[, 1]), gain_lo = apply(r - r[, 1], 2, quantile, 0.025), gain_hi = apply(r - r[, 1], 2, quantile, 0.975),
                                               bmi_beta = co[1], bmi_se = co[2], bmi_p = co[5])
  print(out[[paste0("landmark_", o)]], digits = 3)
}

# held-out cohort test for head circumference (16p11.2 carriers; SVIP and Cardiff both have them): fit in one cohort,
# predict the other.  Cohort term dropped (a held-out cohort has no coefficient).
LC <- list(benchmark = dZ ~ Z0 + dt + sex + locus + ns(age0, 3), `+ BMI` = dZ ~ Z0 + dt + sex + locus + ns(age0, 3) + B0)
hc16 <- droplevels(iv[outcome == "Head circumference" & grepl("16p", locus)])
out$hc_heldout_cohort <- rbindlist(lapply(levels(hc16$cohort), function(co) { tr <- hc16[cohort != co]; te <- hc16[cohort == co]
  pr <- sapply(LC, function(fm) predict(lm(fm, tr), te))
  data.table(train = paste(setdiff(levels(hc16$cohort), co), collapse = "+"), test = co, children = uniqueN(te$id), intervals = nrow(te),
             r2_benchmark = 1 - sum((te$dZ - pr[, 1])^2) / sum((te$dZ - mean(te$dZ))^2), r2_bmi = 1 - sum((te$dZ - pr[, 2])^2) / sum((te$dZ - mean(te$dZ))^2),
             cal_slope_bmi = coef(lm(te$dZ ~ pr[, 2]))[2], bmi_beta_train = coef(lm(LC[[2]], tr))["B0"]) }))
print(out$hc_heldout_cohort, digits = 3)
# calibration of the + BMI model for head circumference, child-grouped 10-fold predictions (one partition)
xh <- droplevels(iv[outcome == "Head circumference"]); idsh <- unique(xh$id); foh <- setNames(sample(rep(1:10, length.out = length(idsh))), idsh)[xh$id]
xh[, `:=`(pred_bench = NA_real_, pred_bmi = NA_real_)]
for (k in 1:10) { xh[foh == k, pred_bench := suppressWarnings(predict(lm(LM[[1]], xh[foh != k]), xh[foh == k]))]
                  xh[foh == k, pred_bmi := suppressWarnings(predict(lm(LM[[2]], xh[foh != k]), xh[foh == k]))] }
out$hc_calibration <- data.table(model = c("benchmark", "+ BMI"), cal_slope = c(coef(lm(dZ ~ pred_bench, xh))[2], coef(lm(dZ ~ pred_bmi, xh))[2]),
                                 rmse = c(sqrt(mean((xh$dZ - xh$pred_bench)^2)), sqrt(mean((xh$dZ - xh$pred_bmi)^2))))
print(out$hc_calibration, digits = 3)

# ------------------------------------------------------------------ sleep x BMI (Dreem headband EEG)
s <- fread("C:/Users/Jonathan Sebat/sleep_arch_data/results/analysis_dataset_per_night.csv")[qc_pass == TRUE]
r <- fread("C:/Users/Jonathan Sebat/sebatlab Dropbox/G2MH/DataFreeze/Feb2026/g2mh_project2_data_release_022026.csv")
b <- r[, .(GUID = sub("_", "", guid), bmi_age = num(dem_age), h = num(med_height_m) * 100 + num(med_height_cm), w = num(med_weight))]
b <- b[!is.na(h) & !is.na(w) & h >= 60 & h <= 230 & w > 5 & w < 300][, bmi := w / (h / 100)^2][bmi >= 10 & bmi <= 70]   # bounds as in 00_qc_growth.R
b <- b[order(GUID, -bmi_age)][, .SD[1], by = GUID]
m <- merge(s, b[, .(GUID, bmi, bmi_age)], by = "GUID")
m <- m[Genotype != "Control"]   # only one control has BMI
m[, `:=`(lbmi = log(bmi), Sex = factor(Sex), Genotype = factor(Genotype))]
pp <- unique(m[, .(GUID, Genotype, Age, bmi_age)])
out$n_sleep <- pp[, .N, by = Genotype]; out$sleep_gap <- summary(pp$Age - pp$bmi_age)
cat("\nsleep sample:", nrow(pp), "participants,", nrow(m), "nights\n"); print(out$n_sleep); print(out$sleep_gap)
out$sleep <- rbindlist(lapply(c("DI", "TST", "SE"), function(y) {
  # BMI is adjusted for age (the release gives one age per participant, used for both BMI and the recording)
  f1 <- lmer(as.formula(paste(y, "~ lbmi + Genotype + ns(Age, 3) + Sex + (1 | GUID)")), m)
  f2 <- lmer(as.formula(paste(y, "~ lbmi * Sex + Genotype + ns(Age, 3) + (1 | GUID)")), m)
  c1 <- coef(summary(f1))["lbmi", ]; c2 <- coef(summary(f2))
  ix <- grep("lbmi:", rownames(c2))
  data.table(outcome = y, beta = c1[1], se = c1[2], p = c1[5], sd_y = sd(m[[y]]),
             beta_x_sex = c2[ix, 1], p_x_sex = c2[ix, 5]) }))
print(out$sleep, digits = 3)
# per-participant panel data: mean depth index adjusted for genotype, age and sex (partial residual wrt BMI)
fr <- lmer(DI ~ lbmi + Genotype + ns(Age, 3) + Sex + (1 | GUID), m)
m[, DI_adj := DI - (predict(fr, re.form = NA) - fixef(fr)["lbmi"] * lbmi) + fixef(fr)["(Intercept)"]]
sp <- m[, .(DI_adj = mean(DI_adj), nights = .N, bmi = bmi[1], lbmi = lbmi[1]), by = .(GUID, Genotype, Sex)]

saveRDS(list(f = f, visits = visits, cvr = cvr, loco = loco, sp = sp, iv = iv, lcv = lcv, xh = xh, out = out), file.path(PRIV, "worked_example_panels.rds"))
sink(file.path(REPO, "figures", "Figure4_worked_example_numbers.txt"))
cat("COMET-ASD Figure 4 (worked example): aggregate numbers. Built", format(Sys.Date()), "by analysis/A1_worked_example.R\n\n")
for (nm in names(out)) { cat("==", nm, "\n"); print(out[[nm]], digits = 3); cat("\n") }
sink()
