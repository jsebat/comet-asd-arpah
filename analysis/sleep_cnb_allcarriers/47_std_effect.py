# Standardized sleep-efficiency effect (SD of CNB accuracy per SD of headband sleep efficiency), old vs all-carrier composite.
# Same pooled model as 46 (genotype, age, age^2, sex, site), with sleep efficiency and the composite z-scored in the analysis sample.
# The old-composite line is a check against the 0.527 (SE 0.132, n 58) used in A5_power.R.  n80 = n x (2.8 x SE / |est|)^2.
import sys, csv, math, numpy as np, pandas as pd
from scipy import stats
sys.path.insert(0, "/expanse/projects/sebat1/jsebat/comet_asd_arpah/sleep_cnb_allcarriers_2026-11-30/code")
R = "/expanse/projects/sebat1/g2mh_data/empatica_1309_analysis"
FA = "/expanse/projects/sebat1/a1sriniv/g2mh/report_pipeline/clinical/fa_phenotypes.csv"
ACC = ["cnb_adt_pc_z", "cnb_cpf_cr_z", "cnb_cpt_ptp_z", "cnb_er40_cr_z", "cnb_lnb_mcr_z", "cnb_medf_pc_z", "cnb_pcet_acc2_z", "cnb_plot_pc_z",
       "cnb_pmat_pc_z", "cnb_tap_tot_z", "cnb_volt_cr_z"]
MISSING = ("", "NA", "nan", "None", ".", "NI", "M", "UNK")
fa = pd.read_csv(FA, dtype=str, low_memory=False); fa = fa[fa.rarecnv_id.notna()].drop_duplicates("rarecnv_id", keep="last").set_index("rarecnv_id")
Z = fa[ACC].apply(lambda s: pd.to_numeric(s.where(~s.astype(str).str.strip().isin(MISSING)), errors="coerce"))
comp = Z.mean(axis=1).where(Z.notna().sum(axis=1) >= 7).round(5)
M = pd.read_csv(f"{R}/aim4/master/G2MH_wearable_phenotypes_per_participant.csv", low_memory=False)
M = M[(M.visit == 1) & (M.link_status == "linked") & M.genotype.isin(["16pDel", "16pDup", "22qDel", "22qDup"])]
O = pd.read_csv(f"{R}/aim3/outcomes.csv", dtype={"rarecnv_id": str})
D0 = M.drop(columns=[c for c in ("rarecnv_id", "cnb_acc") if c in M.columns]).merge(O[["empatica_id", "rarecnv_id", "cnb_acc"]], on="empatica_id").copy()
D0["cnb_all"] = D0.rarecnv_id.map(comp)
for col, lab in (("cnb_acc", "old composite"), ("cnb_all", "all carriers")):
    D = D0[np.isfinite(D0[col]) & np.isfinite(D0.hb_SE)].copy()
    x = (D.hb_SE - D.hb_SE.mean()) / D.hb_SE.std(); y = (D[col] - D[col].mean()) / D[col].std(); a = D.age_at_recording - D.age_at_recording.mean()
    dm = lambda c: [v for v in pd.get_dummies(D[c].astype(str), drop_first=True).to_numpy(float).T if v.std() > 0]
    X = np.column_stack([np.ones(len(D)), x, a, a ** 2] + dm("genotype") + dm("sex") + dm("site"))
    b, *_ = np.linalg.lstsq(X, y.to_numpy(float), rcond=None); df = len(y) - np.linalg.matrix_rank(X)
    se = math.sqrt((np.linalg.pinv(X.T @ X) * ((y.to_numpy(float) - X @ b) ** 2).sum() / df)[1, 1])
    print(f"{lab}: n {len(D)}  SD per SD {b[1]:.3f}  SE {se:.3f}  P {2 * stats.t.sf(abs(b[1] / se), df):.2g}  n80 {len(D) * (2.8 * se / abs(b[1])) ** 2:.0f}  sd(SE) {D.hb_SE.std():.4f}  sd(composite) {D[col].std():.3f}")
print("pooled P, all carriers, raw scale: see aim3_SE_cnb_by_group_allcarriers.csv")
print(pd.read_csv("/expanse/projects/sebat1/jsebat/comet_asd_arpah/sleep_cnb_allcarriers_2026-11-30/results/aim3_SE_cnb_by_group_allcarriers.csv").to_string(index=False))
