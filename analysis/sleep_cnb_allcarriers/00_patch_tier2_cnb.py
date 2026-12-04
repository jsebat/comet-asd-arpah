# Correction 2026-11-30: the sleep-cohort table tier2_g2mh_v3.csv took cnb_acc from empatica_1309_analysis/aim3/outcomes.csv, whose
# composite came from cnb_model_data.tsv (sequenced participants only).  This writes a copy of the table with the Penn CNB accuracy
# composite computed for EVERY carrier from clinical/fa_phenotypes.csv, same rule as build_cnb_model_data.py (mean of the 11 canonical
# accuracy measures, at least 7 present).  Nothing else in the table changes.  Counts only are printed.
# Usage: python -I 00_patch_tier2_cnb.py <old tier2 csv> <new tier2 csv>
import sys, math, pandas as pd
OLD, NEW = sys.argv[1:3]
FA = "/expanse/projects/sebat1/a1sriniv/g2mh/report_pipeline/clinical/fa_phenotypes.csv"
ACC = ["cnb_adt_pc_z", "cnb_cpf_cr_z", "cnb_cpt_ptp_z", "cnb_er40_cr_z", "cnb_lnb_mcr_z", "cnb_medf_pc_z", "cnb_pcet_acc2_z", "cnb_plot_pc_z",
       "cnb_pmat_pc_z", "cnb_tap_tot_z", "cnb_volt_cr_z"]
MISSING = ("", "NA", "nan", "None", ".", "NI", "M", "UNK")
fa = pd.read_csv(FA, dtype=str, low_memory=False); fa = fa[fa.rarecnv_id.notna()].drop_duplicates("rarecnv_id", keep="last").set_index("rarecnv_id")
Z = fa[ACC].apply(lambda s: pd.to_numeric(s.where(~s.astype(str).str.strip().isin(MISSING)), errors="coerce"))
comp = Z.mean(axis=1).where(Z.notna().sum(axis=1) >= math.ceil(0.6 * len(ACC))).round(5)
T = pd.read_csv(OLD, dtype={"rarecnv_id": str, "family": str})
old = pd.to_numeric(T.cnb_acc, errors="coerce"); new = T.rarecnv_id.map(comp)
both = old.notna() & new.notna()
print("rows", len(T), "| old cnb_acc", int(old.notna().sum()), "| new cnb_acc", int(new.notna().sum()), "| both", int(both.sum()),
      "| max abs diff where both", float((old[both] - new[both]).abs().max()), "| old present but new missing", int((old.notna() & new.isna()).sum()))
print("new cnb_acc by genotype:", T[new.notna()].genotype.value_counts().to_dict(), "| with hb_SE too:", T[new.notna() & T.hb_SE.notna()].genotype.value_counts().to_dict())
T["cnb_acc"] = new.where(new.notna(), old)
T.to_csv(NEW, index=False); print("written", NEW)
