# A7_by_genotype.R restricted to ages under 18 (Jon, 2026-11-21): visits at age < 18 only, and visit pairs whose two visits are both < 18.
# Nothing else differs from A7.  Head growth and BMI in ONE combined dataset, split by genotype (no discovery / test split).
# Cohorts: Simons VIP and Cardiff (cnv-growth-bmi hc_visits.rds) plus G2MH 22q11.2 clinic restricted to the standard LCR22A-D CNV.
# All head-circumference Z scores are UK90, BMI Z scores WHO / WHO 2007; same cleaning rules in every cohort.
# For each genotype (16p11.2 del, 16p11.2 dup, 22q11.2 del, 22q11.2 dup) and for all carriers:
#   1. Same visit: head-circumference Z per SD of BMI Z (one row per child, mean over visits; sex and cohort adjusted).
#   2. Next visit: change in head-circumference Z to the next visit per SD of BMI Z at the visit
#      (current Z, interval, sex, cohort, spline of age; child random intercept).
#   3. Prediction: child-grouped 10-fold cross-validation (100 repeats) of the benchmark with and without BMI.
#   Heterogeneity across the four genotypes is tested for 1 and 2.
#   # null model: none; coefficient tests are the models' own, prediction is compared with the benchmark out of sample.
# The earlier frozen-model test (A4) stays on record in figures/Replication_G2MH22q_numbers.txt.
suppressPackageStartupMessages({ library(data.table); library(lmerTest); library(splines) })
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
PRIV <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH_data"
set.seed(20261119); out <- list()
GEN <- c("16p11.2 del", "16p11.2 dup", "22q11.2 del", "22q11.2 dup")
hv <- as.data.table(readRDS("C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/CNV_growth_trajectories_data/hc_visits.rds"))
hv <- hv[cohort %in% c("SVIP", "Cardiff"), .(id = as.character(id), cohort = as.character(cohort), locus = as.character(locus), sex = as.character(sex), age, hcz, bmiz)]
cv <- readRDS(file.path(PRIV, "g2mh22q_replication_panels.rds"))$v[brk == "A-D", .(id = paste0("G2MH22q:", id), cohort = "G2MH22q", locus, sex, age, hcz, bmiz)]
V <- rbind(hv, cv)[locus %in% GEN & !is.na(bmiz)][age < 18]
tr <- readRDS(file.path(PRIV, "worked_example_panels.rds"))$iv[outcome == "Head circumference", .(id = as.character(id), age0, dt, Z0, dZ, B0, sex = as.character(sex), locus = as.character(locus), cohort = as.character(cohort))]
ch <- readRDS(file.path(PRIV, "g2mh22q_replication_panels.rds"))$iv[brk == "A-D", .(id = paste0("G2MH22q:", id), age0, dt, Z0, dZ, B0, sex = as.character(sex), locus = as.character(locus), cohort = "G2MH22q")]
I <- rbind(tr, ch)[age0 + dt < 18]
out$n_same_visit <- dcast(V[, .(children = uniqueN(id)), by = .(locus, cohort)], locus ~ cohort, value.var = "children", fill = 0)[, total := Cardiff + G2MH22q + SVIP][]
out$n_next_visit <- merge(dcast(I[, .(children = uniqueN(id)), by = .(locus, cohort)], locus ~ cohort, value.var = "children", fill = 0), I[, .(children = uniqueN(id), pairs = .N, median_age = round(median(age0), 1), median_interval = round(median(dt), 2)), by = locus], by = "locus")
adj <- function(x, v) if (uniqueN(x[[v]]) > 1) paste("+", v) else ""
cs <- V[, .(hcz = mean(hcz), bmiz = mean(bmiz)), by = .(id, locus, sex, cohort)]
f1 <- function(x, lab) { m <- summary(lm(as.formula(paste("hcz ~ bmiz + sex", adj(x, "cohort"), adj(x, "locus"))), x))$coefficients["bmiz", ]
  data.table(genotype = lab, children = nrow(x), beta = m[1], se = m[2], p = m[4]) }
out$same_visit <- rbind(rbindlist(lapply(GEN, function(g) f1(cs[locus == g], g))), f1(cs, "All carriers"))
out$same_visit_heterogeneity_p <- anova(lm(hcz ~ bmiz + sex + cohort + locus, cs), lm(hcz ~ bmiz * locus + sex + cohort, cs))$`Pr(>F)`[2]
f2 <- function(x, lab) { m <- summary(lmer(as.formula(paste("dZ ~ Z0 + dt + sex", adj(x, "cohort"), adj(x, "locus"), "+ ns(age0, 3) + B0 + (1 | id)")), x))$coefficients["B0", ]
  data.table(genotype = lab, children = uniqueN(x$id), pairs = nrow(x), beta = m[1], se = m[2], p = m[5]) }
out$next_visit <- rbind(rbindlist(lapply(GEN, function(g) f2(I[locus == g], g))), f2(I, "All carriers"))
m0 <- lmer(dZ ~ Z0 + dt + sex + cohort + locus + ns(age0, 3) + B0 + (1 | id), I, REML = FALSE); m1 <- lmer(dZ ~ Z0 + dt + sex + cohort + ns(age0, 3) + B0 * locus + (1 | id), I, REML = FALSE)
out$next_visit_heterogeneity_p <- anova(m0, m1)$`Pr(>Chisq)`[2]
cvg <- function(x, lab, reps = 100) { x <- copy(x); ids <- unique(x$id)
  f0 <- as.formula(paste("dZ ~ Z0 + dt + sex", adj(x, "cohort"), adj(x, "locus"), "+ ns(age0, 3)")); fb <- update(f0, . ~ . + B0)
  r <- replicate(reps, { fo <- setNames(sample(rep(1:10, length.out = length(ids))), ids)[x$id]
    sapply(list(f0, fb), function(fm) { p <- numeric(nrow(x)); for (k in 1:10) p[fo == k] <- suppressWarnings(predict(lm(fm, x[fo != k]), x[fo == k])); 1 - sum((x$dZ - p)^2) / sum((x$dZ - mean(x$dZ))^2) }) })
  data.table(genotype = lab, r2_benchmark = mean(r[1, ]), r2_bmi = mean(r[2, ]), gain = mean(r[2, ] - r[1, ]), gain_lo = quantile(r[2, ] - r[1, ], 0.025), gain_hi = quantile(r[2, ] - r[1, ], 0.975),
             b_lo = quantile(r[1, ], 0.025), b_hi = quantile(r[1, ], 0.975), m_lo = quantile(r[2, ], 0.025), m_hi = quantile(r[2, ], 0.975)) }
out$prediction <- rbind(rbindlist(lapply(GEN, function(g) cvg(I[locus == g], g))), cvg(I, "All carriers"))
options(width = 220); for (nm in names(out)) { cat("\n==", nm, "\n"); print(out[[nm]], digits = 3) }
saveRDS(list(out = out, I = I, V = V), file.path(PRIV, "by_genotype_panels_under18.rds"))
sink(file.path(REPO, "figures", "Head_growth_by_genotype_under18_numbers.txt"))
cat("Head growth and BMI, one combined dataset (Simons VIP, Cardiff, G2MH22q A-D), by genotype, ages under 18. Built", format(Sys.Date()), "by analysis/A9_by_genotype_under18.R. Aggregate numbers only.\n")
for (nm in names(out)) { cat("\n==", nm, "\n"); print(out[[nm]], digits = 3) }
sink()
