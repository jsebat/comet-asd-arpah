# Headband sleep efficiency vs Penn CNB accuracy, by CNV group -- ALL carriers with CNB scores (2026-11-30).
# Correction to 44_aim3_stratified.R: that run took the CNB accuracy composite from cnb_model_data.tsv, which is built from the
# sequenced (WGS) sample only, so wearable participants without WGS lost their CNB scores (16p11.2 duplication: 3 of 10).
# Here the composite is computed for every participant from clinical/fa_phenotypes.csv with the SAME rule as
# build_cnb_model_data.py: mean of the 11 canonical accuracy measures (one per test, all oriented higher = better),
# at least 60% of them present (7 of 11).  Everything else is as in 44_aim3_stratified.R:
#   rows: visit 1, linked, 16p/22q deletion or duplication, finite hb_SE and composite
#   pooled model:  cnb_acc ~ SE10 + genotype + age_c + age_c^2 + sex + site       (SE10 = sleep efficiency per 10 points)
#   by group:      cnb_acc ~ SE10 + age_c + age_c^2 + sex                           (groups with n >= 8)
# A first block reruns the model with the OLD composite to confirm this script reproduces the earlier numbers.
# Usage: python -I 46_aim3_stratified_allcarriers.py <out_dir>
import sys, os, csv, math, numpy as np, pandas as pd
from scipy import stats
csv.field_size_limit(10 ** 9)
R = "/expanse/projects/sebat1/g2mh_data/empatica_1309_analysis"
FA = "/expanse/projects/sebat1/a1sriniv/g2mh/report_pipeline/clinical/fa_phenotypes.csv"
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ACC = ["cnb_adt_pc_z", "cnb_cpf_cr_z", "cnb_cpt_ptp_z", "cnb_er40_cr_z", "cnb_lnb_mcr_z", "cnb_medf_pc_z", "cnb_pcet_acc2_z", "cnb_plot_pc_z",
       "cnb_pmat_pc_z", "cnb_tap_tot_z", "cnb_volt_cr_z"]
MISSING = ("", "NA", "nan", "None", ".", "NI", "M", "UNK")
fa = pd.read_csv(FA, dtype=str, low_memory=False)
fa = fa[fa.rarecnv_id.notna()].drop_duplicates("rarecnv_id", keep="last").set_index("rarecnv_id")   # the build script keeps the last row per id
Z = fa[ACC].apply(lambda s: pd.to_numeric(s.where(~s.astype(str).str.strip().isin(MISSING)), errors="coerce"))
n_ok = Z.notna().sum(axis=1); comp = Z.mean(axis=1).where(n_ok >= math.ceil(0.6 * len(ACC))).round(5)
M = pd.read_csv(f"{R}/aim4/master/G2MH_wearable_phenotypes_per_participant.csv", low_memory=False)
M = M[(M.visit == 1) & (M.link_status == "linked") & M.genotype.isin(["16pDel", "16pDup", "22qDel", "22qDup"])]
O = pd.read_csv(f"{R}/aim3/outcomes.csv", dtype={"rarecnv_id": str})
D0 = M.drop(columns=[c for c in ("rarecnv_id", "cnb_acc") if c in M.columns]).merge(O[["empatica_id", "rarecnv_id", "cnb_acc"]], on="empatica_id")   # ids as in 40_aim3_outcomes.py
D0["cnb_all"] = D0.rarecnv_id.map(comp)
both = D0.dropna(subset=["cnb_acc", "cnb_all"]); print("old vs new composite where both exist: n", len(both), "max abs diff", float((both.cnb_acc - both.cnb_all).abs().max()))

def ols(X, y, k=1):
    b, *_ = np.linalg.lstsq(X, y, rcond=None); df = len(y) - np.linalg.matrix_rank(X)
    V = np.linalg.pinv(X.T @ X) * ((y - X @ b) ** 2).sum() / df; se = math.sqrt(V[k, k]); t = stats.t.ppf(0.975, df)
    return b[k], b[k] - t * se, b[k] + t * se, 2 * stats.t.sf(abs(b[k] / se), df)
def run(col, label):
    D = D0[np.isfinite(D0[col]) & np.isfinite(D0.hb_SE)].copy()
    if D.hb_SE.max() > 1.5: D["hb_SE"] = D.hb_SE / 100
    D["SE10"] = D.hb_SE * 10; D["age_c"] = D.age_at_recording - D.age_at_recording.mean()
    base = lambda d: [np.ones(len(d)), d.SE10.to_numpy(float), d.age_c.to_numpy(float), d.age_c.to_numpy(float) ** 2]
    def dummies(d, c):
        x = pd.get_dummies(d[c].astype(str), drop_first=True).to_numpy(float); return [x[:, j] for j in range(x.shape[1]) if x[:, j].std() > 0]
    rows = []
    for g, lab in (("16pDel", "16p deletion"), ("16pDup", "16p duplication"), ("22qDel", "22q deletion"), ("22qDup", "22q duplication")):
        d = D[D.genotype == g]
        if len(d) < 8: rows.append(dict(group=lab, n=len(d), est=np.nan, lo=np.nan, hi=np.nan, p=np.nan)); continue
        e, lo, hi, p = ols(np.column_stack(base(d) + dummies(d, "sex")), d[col].to_numpy(float)); rows.append(dict(group=lab, n=len(d), est=e, lo=lo, hi=hi, p=p))
    e, lo, hi, p = ols(np.column_stack(base(D) + dummies(D, "genotype") + dummies(D, "sex") + dummies(D, "site")), D[col].to_numpy(float))
    rows.append(dict(group="All carriers (pooled)", n=len(D), est=e, lo=lo, hi=hi, p=p))
    S = pd.DataFrame(rows); print("\n==", label); print(S.round(4).to_string(index=False)); return S
run("cnb_acc", "OLD composite (sequenced participants only) -- should match aim3_SE_cnb_by_group.csv")
S = run("cnb_all", "NEW composite (all carriers with CNB scores)")
S.to_csv(os.path.join(OUT, "aim3_SE_cnb_by_group_allcarriers.csv"), index=False)
print("\nwritten", os.path.join(OUT, "aim3_SE_cnb_by_group_allcarriers.csv"))
