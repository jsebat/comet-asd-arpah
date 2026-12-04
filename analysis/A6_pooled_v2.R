# Head-growth model v2: discovery cohorts (Simons VIP, Cardiff) plus the G2MH 22q11.2 clinic dataset, run AFTER the frozen-model
# replication test (A4).  Exploratory; labelled v2 everywhere.
#   1. Positive control in G2MH22q: BMI Z and head-circumference Z at the same visit (the Figure 2 association).
#   2. Prospective BMI effect (change in head-circumference Z to the next visit per SD of BMI Z) by data set and locus,
#      same covariates as the frozen model, child random intercept; heterogeneity between 16p11.2 and 22q11.2.
#   3. Pooled v2 model with a locus-specific BMI slope; child-grouped 10-fold cross-validation (100 repeats).
#   # null model: none; coefficient tests are the mixed model's own, prediction is compared with the benchmark out of sample.
suppressPackageStartupMessages({ library(data.table); library(lmerTest); library(splines) })
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
PRIV <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH_data"
C <- readRDS(file.path(PRIV, "g2mh22q_replication_panels.rds")); T <- readRDS(file.path(PRIV, "worked_example_panels.rds"))
set.seed(20261119); out <- list()
# Restricted to the standard LCR22A-D CNV in G2MH22q (J. Sebat, 2026-11-19); set RESTRICT <- NULL for all breakpoint classes.
RESTRICT <- "A-D"
v <- C$v; if (!is.null(RESTRICT)) { v <- v[brk %in% RESTRICT]; C$iv <- C$iv[brk %in% RESTRICT] }
out$restriction <- if (is.null(RESTRICT)) "none" else paste("G2MH22q restricted to breakpoints", RESTRICT)
cs <- v[!is.na(bmiz), .(hcz = mean(hcz), bmiz = mean(bmiz)), by = .(id, locus, sex)]
out$g2mh22q_cross_sectional <- rbindlist(lapply(c("22q11.2 del", "22q11.2 dup"), function(L) { f <- summary(lm(hcz ~ bmiz + sex, cs[locus == L]))$coefficients["bmiz", ]
  data.table(locus = L, children = cs[locus == L, .N], beta = f[1], se = f[2], p = f[4]) }))
tr <- T$iv[outcome == "Head circumference", .(id, age0, dt, Z0, dZ, B0, sex = as.character(sex), locus = as.character(locus), cohort = as.character(cohort))]
ch <- C$iv[, .(id = paste0("G2MH22q:", id), age0, dt, Z0, dZ, B0, sex = as.character(sex), locus = as.character(locus), cohort = "G2MH22q")]
A <- rbind(tr, ch)[, grp := ifelse(grepl("16p", locus), "16p11.2", "22q11.2")]
out$n <- A[, .(children = uniqueN(id), intervals = .N), by = .(cohort, locus)][order(cohort, locus)]
fitb <- function(x, lab) { x <- droplevels(copy(x)[, `:=`(sex = factor(sex), locus = factor(locus), cohort = factor(cohort))])
  f <- paste("dZ ~ Z0 + dt + sex +", if (nlevels(x$locus) > 1) "locus +" else "", if (nlevels(x$cohort) > 1) "cohort +" else "", "ns(age0, 3) + B0 + (1 | id)")
  m <- summary(lmer(as.formula(f), x))$coefficients["B0", ]
  data.table(set = lab, children = uniqueN(x$id), intervals = nrow(x), beta = m[1], se = m[2], p = m[5]) }
out$prospective <- rbind(fitb(tr, "Discovery, all (Simons VIP + Cardiff)"), fitb(tr[grepl("16p", locus)], "Discovery, 16p11.2"), fitb(tr[grepl("22q", locus)], "Discovery, 22q11.2 (Cardiff)"),
                         fitb(ch, "G2MH22q, 22q11.2 (independent)"), fitb(ch[locus == "22q11.2 del"], "G2MH22q, 22q11.2 deletion"), fitb(ch[locus == "22q11.2 dup"], "G2MH22q, 22q11.2 duplication"),
                         fitb(A[grp == "22q11.2"], "All 22q11.2 (Cardiff + G2MH22q)"), fitb(A, "All cohorts, v2"))
A[, `:=`(sex = factor(sex), locus = factor(locus), cohort = factor(cohort), grp = factor(grp))]
m1 <- lmer(dZ ~ Z0 + dt + sex + locus + cohort + ns(age0, 3) + B0 + (1 | id), A, REML = FALSE)
m2 <- lmer(dZ ~ Z0 + dt + sex + locus + cohort + ns(age0, 3) + B0 * grp + (1 | id), A, REML = FALSE)
out$heterogeneity_16p_vs_22q <- data.table(p_lrt = anova(m1, m2)$`Pr(>Chisq)`[2], as.data.table(coef(summary(m2)), keep.rownames = "term")[grepl("B0", term)])
# z test of discovery-all vs G2MH22q estimates
d <- out$prospective; a <- d[set == "Discovery, all (Simons VIP + Cardiff)"]; b <- d[set == "G2MH22q, 22q11.2 (independent)"]
out$discovery_vs_g2mh22q <- data.table(diff = a$beta - b$beta, z = (a$beta - b$beta) / sqrt(a$se^2 + b$se^2), p = 2 * pnorm(-abs((a$beta - b$beta) / sqrt(a$se^2 + b$se^2))))
F <- list(benchmark = dZ ~ Z0 + dt + sex + locus + cohort + ns(age0, 3), `+ BMI` = dZ ~ Z0 + dt + sex + locus + cohort + ns(age0, 3) + B0,
          `+ BMI by locus (16p / 22q)` = dZ ~ Z0 + dt + sex + locus + cohort + ns(age0, 3) + B0:grp)
ids <- unique(A$id)
cv <- t(replicate(100, { fo <- setNames(sample(rep(1:10, length.out = length(ids))), ids)[A$id]
  sapply(F, function(fm) { p <- numeric(nrow(A)); for (k in 1:10) p[fo == k] <- suppressWarnings(predict(lm(fm, A[fo != k]), A[fo == k])); 1 - sum((A$dZ - p)^2) / sum((A$dZ - mean(A$dZ))^2) }) }))
out$cv_v2 <- data.table(model = names(F), cv_r2 = colMeans(cv), gain = colMeans(cv - cv[, 1]), gain_lo = apply(cv - cv[, 1], 2, quantile, 0.025), gain_hi = apply(cv - cv[, 1], 2, quantile, 0.975))
for (nm in names(out)) { cat("\n==", nm, "\n"); print(out[[nm]], digits = 3) }
saveRDS(out, file.path(PRIV, "pooled_v2_out.rds")); saveRDS(C$iv, file.path(PRIV, "g2mh22q_AD_intervals.rds"))
sink(file.path(REPO, "figures", "Replication_G2MH22q_numbers.txt"), append = TRUE)
cat("\n\n################ v2 (exploratory, after the frozen test): analysis/A6_pooled_v2.R, built", format(Sys.Date()), "\n")
for (nm in names(out)) { cat("\n==", nm, "\n"); print(out[[nm]], digits = 3) }
sink()
