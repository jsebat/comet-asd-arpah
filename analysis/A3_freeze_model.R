# Freeze the primary longitudinal model (v1) BEFORE the new 22q11.2 growth data arrive (expected late Nov 2026).
# Writes spec/primary_model_v1.json: coefficients of the benchmark and the benchmark + BMI models, fitted on all
# day-one data, with the spline knots, the replication test and its pass rule.  Aggregate numbers only.
# The cohort term is left out (a new cohort has no coefficient).
#
# Replication test (A4, to be run once on the new data, no refitting):
#   predict the change in Z to the next visit for each interval of the new children with both frozen models;
#   pass = (1) out-of-sample R2 of benchmark + BMI exceeds the benchmark's, 95% bootstrap interval of the difference
#   (children resampled) above 0, and (2) calibration slope of benchmark + BMI within 0.8-1.2.
#   # null model: none; this is a fixed-coefficient prediction test in independent children.
suppressPackageStartupMessages({ library(data.table); library(splines); library(jsonlite) })
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
P <- readRDS("C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH_data/worked_example_panels.rds")
spec <- list(version = "v1", frozen = as.character(Sys.Date()),
             design = "every visit is an index visit; outcome = change in Z to the next visit; predictors measured at the visit",
             pass_rule = "R2(benchmark + BMI) > R2(benchmark) in new children, 95% bootstrap interval of the difference above 0; calibration slope 0.8-1.2",
             scoring = "head circumference: UK90 Z; BMI: WHO Z (< 5 y) and WHO 2007 Z (5-18 y); height: genomatrix Z; cleaning as in cnv-growth-bmi 00_helpers.R and 07_hc_trajectories.R",
             models = list())
for (o in c("Head circumference", "Height")) {
  x <- droplevels(P$iv[outcome == o])
  kn <- attr(ns(x$age0, 3), "knots"); bk <- attr(ns(x$age0, 3), "Boundary.knots")
  x[, c("a1", "a2", "a3") := as.data.table(ns(age0, knots = kn, Boundary.knots = bk))]
  f0 <- lm(dZ ~ Z0 + dt + sex + locus + a1 + a2 + a3, x); f1 <- lm(dZ ~ Z0 + dt + sex + locus + a1 + a2 + a3 + B0, x)
  spec$models[[o]] <- list(children = uniqueN(x$id), intervals = nrow(x), min_interval_y = min(x$dt), age_range = range(x$age0),
                           spline = list(type = "splines::ns(age at visit)", knots = as.numeric(kn), boundary_knots = as.numeric(bk)),
                           reference_levels = list(sex = levels(x$sex)[1], locus = levels(x$locus)[1]),
                           benchmark = as.list(round(coef(f0), 6)), benchmark_plus_bmi = as.list(round(coef(f1), 6)),
                           bmi_se = round(coef(summary(f1))["B0", 2], 6), bmi_p = signif(coef(summary(f1))["B0", 4], 3))
  cat(o, ": BMI", coef(f1)["B0"], "p", coef(summary(f1))["B0", 4], "\n")
}
write_json(spec, file.path(REPO, "spec", "primary_model_v1.json"), pretty = TRUE, auto_unbox = TRUE, digits = NA)
