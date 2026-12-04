# BMI effects on HEIGHT and HEAD SIZE by AGE WINDOW, one analysis per genotype (J. Sebat, 2026-11-19: the BMI effect on height is
# age dependent, growth promoting from about 8 to 13 y; a single BMI coefficient across ages hides it).
# Data: one combined dataset. Height: cnv-growth-bmi analysis_table (Simons VIP, Searchlight, Cardiff, G2MH, CHU-SJ) + G2MH 22q11.2 clinic (A-D).
#       Head circumference: hc_visits (Simons VIP, Cardiff) + G2MH 22q11.2 clinic (A-D), as in A7.
# Windows (those of the BMI paper, cnv-growth-bmi 05 and 07): height 2-8, 8-13, 13-18 y; head circumference < 2, 2-5, 5-18 y.
# For each genotype and window:
#   same visit : Z ~ BMI Z + sex + age + cohort, child random intercept (all visits in the window)
#   next visit : change in Z to the next visit ~ BMI Z + current Z + interval + sex + cohort, child random intercept
#                (window = age at the first visit of the pair; height pairs >= 0.5 y apart, head circumference >= 0.1 y, as in the paper)
# Tests: does the BMI effect differ between windows within a genotype (BMI x window), and between genotypes within a window (BMI x genotype)?
#   # null model: none; tests are the mixed models' own likelihood-ratio tests.
# Scoring: height WHO (< 5 y) / WHO 2007; BMI WHO / WHO 2007; head circumference UK90.  Cleaning: cnv-growth-bmi 00_helpers.R rules.
suppressPackageStartupMessages({ library(data.table); library(lmerTest); library(openxlsx) })
.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths())); suppressPackageStartupMessages(library(childsds))
REPO <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH"
PRIV <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/COMET_ASD_ARPAH_data"
XL <- "C:/Users/Jonathan Sebat/sebatlab Dropbox/G2MH/NetworkPaper/AnalysisByMolly/Clinical/Growth Dataset for Sebat.xlsx"
source("C:/Users/Jonathan Sebat/sebatlab Dropbox/Jon/Claude/cnv-growth-bmi_master/00_helpers.R")   # tab, LOCI, clean_visits
out <- list()
# ---------------------------------------------------------------- G2MH22q heights (A-D), scored and cleaned like the other cohorts
ix <- as.data.table(read.xlsx(XL, sheet = "Index")); setnames(ix, c("id", "type", "brk", "nonlcr", "sex", "asd", "age_now", "n_ht", "n_wt", "n_ofc"))
rd <- function(s) { x <- as.data.table(read.xlsx(XL, sheet = s)); setnames(x, c("id", "age", "label", "value", "unit")); x[, .(value = mean(value)), by = .(id, age = round(age, 5))] }
ch <- merge(rd("Height")[, .(id, age, h = value)], rd("Weight")[, .(id, age, w = value)], by = c("id", "age"))
ch <- merge(ch, ix[brk == "A-D" & type %in% c("Deletion", "Duplication"), .(id, type, sex = tolower(Sex <- sex))], by = "id")
ch <- ch[sex %in% c("male", "female") & age >= 2 & age < 18 & h >= 60 & h <= 210]
ch[, bmi := w / (h / 100)^2]; ch <- ch[bmi >= 10 & bmi <= 70]
sc <- function(v, age, sex, item) { z <- rep(NA_real_, length(v)); y <- age < 5
  z[y] <- sds(v[y], age = age[y], sex = sex[y], male = "male", female = "female", item = item, ref = who.ref)
  z[!y] <- sds(v[!y], age = age[!y], sex = sex[!y], male = "male", female = "female", item = item, ref = who2007.ref); z }
ch[, `:=`(HEIGHT = sc(h, age, sex, "height"), BMI = sc(bmi, age, sex, "bmi"))]
ch <- ch[!is.na(HEIGHT) & !is.na(BMI) & abs(HEIGHT) <= 5 & abs(BMI) <= 5]
ch <- ch[, .(id = paste0("G2MH22q:", id), cohort = "G2MH22q", locus = ifelse(type == "Deletion", "22q11.2 del", "22q11.2 dup"), sex, age, HEIGHT, BMI, HEIGHT_raw = h)][order(id, age)]
n0 <- nrow(ch); ch <- clean_visits(ch, "HEIGHT"); out$g2mh22q_height_cleaning <- c(visits_before = n0, kept = nrow(ch), children = uniqueN(ch$id))
# ---------------------------------------------------------------- combined height visits
d0 <- tab[locus %in% LOCI & age >= 2 & age < 18 & !is.na(HEIGHT) & !is.na(BMI), .(id, cohort = as.character(cohort), locus = as.character(locus), sex = as.character(sex), age, HEIGHT, BMI, HEIGHT_raw)][order(id, age)]
d0 <- clean_visits(d0, "HEIGHT")
H <- rbind(d0, ch); H <- unique(H, by = c("id", "age"))
H[, win := cut(age, c(2, 8, 13, 18), right = FALSE, labels = c("2-8 y", "8-13 y", "13-18 y"))]
IH <- H[order(id, age)][, if (.N >= 2) .(age0 = head(age, -1), dt = diff(age), Z0 = head(HEIGHT, -1), dZ = diff(HEIGHT), B0 = head(BMI, -1), sex = sex[1], locus = locus[1], cohort = cohort[1]), by = id][dt >= 0.5]
IH[, win := cut(age0, c(2, 8, 13, 18), right = FALSE, labels = c("2-8 y", "8-13 y", "13-18 y"))]
# ---------------------------------------------------------------- head circumference (as in A7)
G <- readRDS(file.path(PRIV, "by_genotype_panels.rds"))
C <- G$V[, .(id, cohort, locus, sex, age, HC = hcz, BMI = bmiz)]; C[, win := cut(age, c(0, 2, 5, 18), right = FALSE, labels = c("<2 y", "2-5 y", "5-18 y"))]
IC <- copy(G$I); IC[, win := cut(age0, c(0, 2, 5, 18), right = FALSE, labels = c("<2 y", "2-5 y", "5-18 y"))]
# ---------------------------------------------------------------- models
adj <- function(x, v) if (uniqueN(x[[v]]) > 1) paste("+", v) else ""
one <- function(x, f, term = "B") { if (uniqueN(x$id) < 15) return(list(NA_real_, NA_real_, NA_real_))
  m <- tryCatch(suppressMessages(suppressWarnings(summary(lmer(as.formula(f), x))$coefficients[term, ])), error = function(e) NULL)
  if (is.null(m)) { m <- summary(lm(as.formula(sub("\\+ \\(1 \\| id\\)", "", f)), x))$coefficients[term, ]; return(list(m[1], m[2], m[4])) }
  list(m[1], m[2], m[5]) }
run <- function(V, I, zcol, lab) {
  V <- copy(V); setnames(V, c(zcol, "BMI"), c("Z", "B")); I <- copy(I); setnames(I, "B0", "B")
  r <- rbindlist(lapply(LOCI, function(g) rbindlist(lapply(levels(V$win), function(w) { x <- V[locus == g & win == w]; y <- I[locus == g & win == w]
    a <- one(x, paste("Z ~ B + sex + age", adj(x, "cohort"), "+ (1 | id)")); b <- one(y, paste("dZ ~ B + Z0 + dt + sex", adj(y, "cohort"), "+ (1 | id)"))
    data.table(outcome = lab, genotype = g, window = w, kids_same = uniqueN(x$id), visits = nrow(x), same_beta = a[[1]], same_se = a[[2]], same_p = a[[3]],
               kids_next = uniqueN(y$id), pairs = nrow(y), next_beta = b[[1]], next_se = b[[2]], next_p = b[[3]]) }))))
  lrt <- function(m0, m1) tryCatch(anova(m0, m1)$`Pr(>Chisq)`[2], error = function(e) NA_real_)
  het <- rbindlist(lapply(LOCI, function(g) { x <- V[locus == g & !is.na(win)]; y <- I[locus == g & !is.na(win)]
    f <- function(d, base) if (uniqueN(d$id) < 30) NA_real_ else suppressMessages(suppressWarnings(lrt(lmer(as.formula(paste(base, "+ win + B", adj(d, "cohort"), "+ (1 | id)")), d, REML = FALSE), lmer(as.formula(paste(base, "+ win * B", adj(d, "cohort"), "+ (1 | id)")), d, REML = FALSE))))
    data.table(outcome = lab, genotype = g, p_same_differs_by_age = f(x, "Z ~ sex + age"), p_next_differs_by_age = f(y, "dZ ~ Z0 + dt + sex")) }))
  hg <- rbindlist(lapply(levels(V$win), function(w) { x <- V[win == w]; y <- I[win == w]
    f <- function(d, base) suppressMessages(suppressWarnings(lrt(lmer(as.formula(paste(base, "+ locus + B + cohort + (1 | id)")), d, REML = FALSE), lmer(as.formula(paste(base, "+ locus * B + cohort + (1 | id)")), d, REML = FALSE))))
    data.table(outcome = lab, window = w, p_same_differs_by_genotype = f(x, "Z ~ sex + age"), p_next_differs_by_genotype = f(y, "dZ ~ Z0 + dt + sex")) }))
  list(r, het, hg) }
hh <- run(H, IH, "HEIGHT", "Height"); cc <- run(C, IC, "HC", "Head circumference")
out$by_window <- rbind(hh[[1]], cc[[1]]); out$age_dependence_within_genotype <- rbind(hh[[2]], cc[[2]]); out$genotype_difference_within_window <- rbind(hh[[3]], cc[[3]])
out$height_cohorts <- dcast(H[, .(children = uniqueN(id)), by = .(locus, cohort)], locus ~ cohort, value.var = "children", fill = 0)
options(width = 230); for (nm in names(out)) { cat("\n==", nm, "\n"); print(out[[nm]], digits = 2) }
saveRDS(list(out = out, H = H, IH = IH), file.path(PRIV, "bmi_by_age_window_panels.rds"))
sink(file.path(REPO, "figures", "BMI_by_age_window_numbers.txt"))
cat("BMI effects on height and head size by age window, one analysis per genotype (combined cohorts; G2MH22q A-D). Built", format(Sys.Date()), "by analysis/A8_bmi_by_age_window.R. Aggregate numbers only.\n")
for (nm in names(out)) { cat("\n==", nm, "\n"); print(out[[nm]], digits = 2) }
sink()
