# Exploratory (Jon 2026-11-30): can Simons Searchlight v14 inform the grey links of the joined model (Figure 5B)?
#   BMI -> apnea, apnea -> sleep, BMI <-> seizures, sleep <-> seizures, BMI -> sleep.  Single-link regressions, not the joined model.
# Data (parent report throughout):
#   apnea    medical history v3.2 / v3.1, "Sleep apnea" ticked among sleep issues.  Denominator: forms with the sleep question
#            answered (no issues, or any issue ticked); "not sure" alone or blank = missing.  Ever = any evaluation.
#   BMI      height and weight from the same form (latest evaluation with both), age = hw_age if given, else age at evaluation.
#            No reference tables used: BMI Z = residual of log BMI on a cubic in age by sex, ages 2-25, scaled to SD 1 (internal).
#   sleep    Children's Sleep Habits Questionnaire total (higher = worse sleep), latest evaluation.  For the apnea link the three
#            breathing items (snores, stops breathing, snorts) are taken out of the total, so the outcome is not the exposure.
#   seizures seizure_history_summary.seizures_ever, else core neuro_seizure (as in A12).
# Models: carriers only; adjusted for age, sex and genetic diagnosis (diagnoses under 30 carriers pooled as "other").
#   Continuous outcome: OLS.  Binary outcome: logistic regression (IRLS), Wald 95% CI.  No family clustering, no multiple-testing correction.
import os, re, numpy as np, pandas as pd
from scipy import stats
SL = r"C:/Users/Jonathan Sebat/sebatlab Dropbox/G2MH/Simons_Searchlight/Simons_Searchlight_Dataset_v14.0/all_cohorts"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures", "searchlight_grey_links")
os.makedirs(OUT, exist_ok=True)
num = lambda s: pd.to_numeric(s, errors="coerce")

core = pd.read_csv(f"{SL}/summary_data/searchlight_core_descriptive_variables.csv", low_memory=False)
core = core[core.result.notna() & ~core.result.isin(["Negative", "Unknown", "Assumed Negative"])].copy()
core["dx"] = core.result.str.replace(r"\s*\(.*\)", "", regex=True).str.replace(r"\s+syndrome$", "", regex=True).str.strip()
core["male"] = core.sex.astype(str).str.lower().str[0].eq("m").astype(float)
sz = pd.read_csv(f"{SL}/summary_data/seizure_history_summary.csv", low_memory=False)[["sfari_id", "seizures_ever"]]
core = core.merge(sz, on="sfari_id", how="left")
s = num(core.seizures_ever); core["szr"] = s.where(s.isin([0, 1]), num(core.neuro_seizure).where(lambda x: x.isin([0, 1])))
core = core[["sfari_id", "dx", "male", "szr"]]

# ---- medical history: apnea and BMI
def medhx(path):
    m = pd.read_csv(path, low_memory=False)
    iss = [c for c in m.columns if c.startswith("sleep_issues_") and not c.endswith("severity") and c not in ("sleep_issues_not_sure",)]
    answered = m[iss].notna().any(axis=1)
    m["apnea"] = np.where(answered, m.sleep_issues_sleep_apnea.notna().astype(float), np.nan)
    h = num(m.height_cm).where(m.height_units == "centimeters", (num(m.height_feet) * 12 + num(m.height_inches).fillna(0)) * 2.54)
    w = num(m.weight_kg).where(m.weight_units == "kilograms", num(m.weight_lbs) * 0.45359237)
    m["h"], m["w"] = h, w
    age = num(m.age_at_evaluation) / 12.0
    if "hw_age" in m: age = num(m.hw_age.astype(str).str.extract(r"^(\d+)\s*year")[0]).add(0.5).fillna(age)
    m["age"] = age; m["age_eval"] = num(m.age_at_evaluation) / 12.0
    return m[["sfari_id", "apnea", "h", "w", "age", "age_eval"]]
mh = pd.concat([medhx(f"{SL}/measure_data/medical_history_version_3.2.csv"), medhx(f"{SL}/measure_data/medical_history_version_3.1.csv")])
ap = mh.dropna(subset=["apnea"]).groupby("sfari_id").agg(apnea=("apnea", "max"), age_ap=("age_eval", "max")).reset_index()
b = mh.dropna(subset=["h", "w", "age"]).copy(); b["bmi"] = b.w / (b.h / 100) ** 2
b = b[b.h.between(60, 210) & b.w.between(7, 200) & b.bmi.between(10, 60) & b.age.between(2, 25)]
b = b.sort_values(["sfari_id", "age"]).groupby("sfari_id").tail(1)[["sfari_id", "bmi", "age"]].rename(columns={"age": "age_bmi"})
b = b.merge(core[["sfari_id", "male"]], on="sfari_id")
b["bmiz"] = np.nan
for sx, x in b.groupby("male"):                                   # internal standardisation: cubic in age, by sex
    A = np.column_stack([np.ones(len(x)), x.age_bmi, x.age_bmi ** 2, x.age_bmi ** 3]); y = np.log(x.bmi.to_numpy())
    r = y - A @ np.linalg.lstsq(A, y, rcond=None)[0]; b.loc[x.index, "bmiz"] = r / r.std()
b = b[["sfari_id", "bmiz", "age_bmi"]]

# ---- sleep questionnaire
c = pd.read_csv(f"{SL}/measure_data/childrens_sleep_habits.csv", low_memory=False)
c["tot"] = num(c.totalscore); c = c[c.tot > 0].copy()
br = c[["q54_snores", "q56_stopsbreathing", "q58_snorts"]].apply(num)
c["tot_nb"] = np.where(br.notna().all(axis=1), c.tot - br.sum(axis=1), np.nan)      # total without the breathing items
c["age_sl"] = num(c.age_at_evaluation) / 12.0
c = c.sort_values(["sfari_id", "age_sl"]).groupby("sfari_id").tail(1)[["sfari_id", "tot", "tot_nb", "age_sl"]]
for k in ("tot", "tot_nb"): c[k + "_z"] = (c[k] - c[k].mean()) / c[k].std()

d = core.merge(ap, on="sfari_id", how="left").merge(b, on="sfari_id", how="left").merge(c, on="sfari_id", how="left")
print("carriers:", len(d)); print(d[["szr", "apnea", "bmiz", "tot_z", "tot_nb_z"]].notna().sum().to_string())
print("apnea prevalence: %.1f%% of %d" % (100 * d.apnea.mean(), d.apnea.notna().sum()), "| seizures: %.1f%%" % (100 * d.szr.mean()))

def design(x, expo, age):
    dx = x.dx.where(x.dx.map(x.dx.value_counts()) >= 30, "other")
    D = pd.get_dummies(dx, drop_first=True).to_numpy(float)
    X = np.column_stack([np.ones(len(x)), x[expo].to_numpy(float), x[age].to_numpy(float), x.male.to_numpy(float), D])
    return X[:, [0, 1] + [k for k in range(2, X.shape[1]) if X[:, k].std() > 0]]
def ols(X, y):
    bt, *_ = np.linalg.lstsq(X, y, rcond=None); df = len(y) - np.linalg.matrix_rank(X)
    se = np.sqrt(((y - X @ bt) ** 2).sum() / df * np.linalg.pinv(X.T @ X)[1, 1])
    return bt[1], se, 2 * stats.t.sf(abs(bt[1] / se), df)
def logit(X, y):
    bt = np.zeros(X.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-np.clip(X @ bt, -30, 30))); W = p * (1 - p)
        step = np.linalg.pinv(X.T @ (X * W[:, None])) @ (X.T @ (y - p)); bt += step
        if np.abs(step).max() < 1e-8: break
    se = np.sqrt(np.linalg.pinv(X.T @ (X * W[:, None]))[1, 1])
    return bt[1], se, 2 * stats.norm.sf(abs(bt[1] / se))

LINKS = [("BMI -> apnea", "bmiz", "apnea", "age_bmi", "logit", "odds ratio per SD of BMI"),
         ("Apnea -> sleep (no breathing items)", "apnea", "tot_nb_z", "age_sl", "ols", "SD of sleep-problem score, apnea vs none"),
         ("Apnea -> sleep (full score)", "apnea", "tot_z", "age_sl", "ols", "SD of sleep-problem score, apnea vs none"),
         ("BMI -> seizures", "bmiz", "szr", "age_bmi", "logit", "odds ratio per SD of BMI"),
         ("Sleep -> seizures", "tot_z", "szr", "age_sl", "logit", "odds ratio per SD of sleep-problem score"),
         ("Seizures -> sleep", "szr", "tot_z", "age_sl", "ols", "SD of sleep-problem score, seizures vs none"),
         ("BMI -> sleep", "bmiz", "tot_z", "age_sl", "ols", "SD of sleep-problem score per SD of BMI"),
         ("Apnea -> seizures", "apnea", "szr", "age_ap", "logit", "odds ratio, apnea vs none")]
rows = []
for name, expo, out, age, kind, unit in LINKS:
    x = d.dropna(subset=[expo, out, age]); X = design(x, expo, age); y = x[out].to_numpy(float)
    est, se, p = (ols if kind == "ols" else logit)(X, y)
    lo, hi = est - 1.96 * se, est + 1.96 * se
    if kind == "logit": est, lo, hi = np.exp(est), np.exp(lo), np.exp(hi)
    extra = f"{int(x[expo].sum())} exposed" if x[expo].isin([0, 1]).all() else (f"{int(y.sum())} with outcome" if kind == "logit" else "")
    rows.append(dict(link=name, n=len(x), detail=extra, estimate=est, lo=lo, hi=hi, p=p, unit=unit))
r = pd.DataFrame(rows); r.to_csv(os.path.join(OUT, "searchlight_grey_links.csv"), index=False)
pd.set_option("display.width", 250); print(r.round(4).to_string())

# apnea -> sleep by diagnosis is too thin; show the largest diagnoses for BMI -> apnea prevalence instead
t = d.dropna(subset=["apnea"]).groupby("dx").apnea.agg(["sum", "count"]); t["pct"] = 100 * t["sum"] / t["count"]
print(t[t["count"] >= 60].sort_values("pct", ascending=False).round(1).to_string())
