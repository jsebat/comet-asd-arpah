# Power of the worked-example analyses, by arm (aggregate inputs only).
# For each analysis: the estimate and its standard error as reported, then
#   power_now   = power of the sample in hand to detect an effect of the observed size (two-sided alpha 0.05)
#   mde80       = smallest effect the sample in hand detects with 80% power  = (1.96 + 0.84) x SE
#   n80         = participants needed for 80% power at the observed effect   = n x ((1.96 + 0.84) x SE / |estimate|)^2
# SE is taken to scale with 1 / sqrt(n).  Observed effects from a discovery sample tend to be too large (winner's curse),
# so n80 is a lower bound, more so for the smaller sample.
# Sources: figures/Figure4_worked_example_numbers.txt (growth, BMI x sleep) and the CNV-sleep-wearables tables on Expanse
# (aim3_association.csv hb_SE base: effect = SD of CNB accuracy per SD of sleep efficiency; ssp_sleep_cognition_results.csv
#  beta_sd; g2mh_headband_mirror_results.csv; ssp_asd_models.csv).
suppressPackageStartupMessages(library(data.table))
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
P <- readRDS("C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH_data/worked_example_panels.rds")
sl <- P$out$sleep[outcome == "DI"]; sdl <- sd(P$sp$lbmi)       # BMI -> sleep depth, per SD of log BMI, in SD of depth
A <- rbindlist(list(
  data.table(arm = "gene-first", analysis = "Sleep efficiency -> cognitive accuracy (Penn CNB), SD per SD", n = 58, est = 0.5266, se = 0.5266 * 0.0992 / 0.3961),
  data.table(arm = "phenotype-first", analysis = "Sleep efficiency -> adaptive function (Vineland composite), SD per SD", n = 179, est = 0.1429, se = 0.1429 * 0.9991 / 2.5134),
  data.table(arm = "gene-first", analysis = "Sleep depth per added copy, 16p11.2 (SD)", n = 64, est = 0.2762, se = 0.1170),
  data.table(arm = "gene-first", analysis = "Sleep depth per added copy, 22q11.2 (SD)", n = 80, est = 0.3067, se = 0.1005),
  data.table(arm = "phenotype-first", analysis = "Sleep depth, autistic vs siblings (SD)", n = 189, est = 0.0711, se = 0.0950),
  data.table(arm = "gene-first", analysis = "BMI -> later head growth, discovery (Z per SD of BMI)", n = 193, est = 0.0995, se = 0.0294),
  data.table(arm = "gene-first", analysis = "BMI -> later height growth (Z per SD of BMI)", n = 248, est = 0.0288, se = 0.0260),
  data.table(arm = "gene-first", analysis = "BMI -> later head growth, G2MH 22q11.2 clinic test (Z per SD of BMI)", n = 415, est = 0.0025, se = 0.0110),
  data.table(arm = "gene-first", analysis = "BMI -> later head growth, 16p11.2 discovery (Z per SD of BMI)", n = 137, est = 0.0749, se = 0.0297),
  data.table(arm = "gene-first", analysis = "BMI with head size at the same visit, G2MH 22q11.2 clinic del (Z per SD)", n = 561, est = 0.374, se = 0.0451),
  data.table(arm = "gene-first", analysis = "BMI with head size at the same visit, G2MH 22q11.2 clinic dup (Z per SD)", n = 96, est = 0.921, se = 0.134),
  data.table(arm = "gene-first", analysis = "BMI -> sleep depth (SD per SD of log BMI)", n = 80, est = sl$beta * sdl / sl$sd_y, se = sl$se * sdl / sl$sd_y)))
K <- qnorm(0.975) + qnorm(0.80)
A[, `:=`(z = est / se, power_now = pnorm(abs(est / se) - qnorm(0.975)) + pnorm(-abs(est / se) - qnorm(0.975)), mde80 = K * se, n80 = ceiling(n * (K * se / abs(est))^2))]
print(A[, .(arm, analysis, n, est = round(est, 3), se = round(se, 3), power_now = round(power_now, 2), mde80 = round(mde80, 2), n80)])
a <- A[1]; b <- A[2]
cat(sprintf("\nSleep efficiency, same question in both arms: effect %.2f vs %.2f SD per SD (ratio %.1f); n for 80%% power %d vs %d (ratio %.1f);\n  difference between arms z = %.2f, p = %.3f\n",
            a$est, b$est, a$est / b$est, a$n80, b$n80, b$n80 / a$n80, (a$est - b$est) / sqrt(a$se^2 + b$se^2), 2 * pnorm(-abs((a$est - b$est) / sqrt(a$se^2 + b$se^2)))))
sink(file.path(REPO, "figures", "power_by_arm.txt"))
cat("COMET-ASD worked example: power by analysis and arm. Built", format(Sys.Date()), "by analysis/A5_power.R\n",
    "power_now = power of the sample in hand at the observed effect; mde80 = smallest effect detectable with 80% power;\n",
    "n80 = participants needed for 80% power at the observed effect (lower bound: observed effects are prone to winner's curse).\n\n")
print(A[, .(arm, analysis, n, est = round(est, 3), se = round(se, 3), power_now = round(power_now, 2), mde80 = round(mde80, 2), n80)])
sink()
