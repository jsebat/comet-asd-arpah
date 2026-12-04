# Append (or replace) the Figure 2 k-n section of figures/Figure2_results_table.md from the aggregate outputs of
# A10_srs_multimodal.R (core SRS model, the figure) and A11_asd_multimodal.R (autism-diagnosis supplement).  No statistic is computed.
import csv, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
MD = os.path.join(F, "Figure2_results_table.md"); MARK = "## Panels k-n."
rd = lambda f: list(csv.DictReader(open(os.path.join(F, f), encoding="utf-8")))
g = lambda v, d=3: "" if v in ("", "NA", None) else f"{float(v):.{d}f}"
p = lambda v: "" if v in ("", "NA", None) else (f"{float(v):.1e}" if float(v) < 0.001 else f"{float(v):.2g}")
L = [MARK + " Growth, sex and genetic background predict autistic traits in CNV carriers (SRS, core model)", "",
     "Built by `analysis/A10_srs_multimodal.R` (numbers also in `figures/SRS_multimodal_numbers.txt`). SRS total, Box-Cox Z against SSC unaffected relatives; "
     "797 carriers (G2MH, Simons VIP, Simons Searchlight; SSC carriers excluded). Benchmark: genotype x cohort + age + SRS form (+ form x age). "
     "Core = benchmark + sex, BMI, ASD PGS, BMI x sex, BMI x ASD PGS. Adult height and head circumference Box-Cox scaled (paper's exponents). "
     "Cross-validation: 10-fold, families kept together, 50 repeats; ranges are the spread over repeats, not confidence intervals. "
     "The core set was chosen from the full-model drop analysis below, so its gain is optimistic; the full model is the primary record.", ""]
L += ["| Model | Out-of-sample R2 | Spread |", "|---|---|---|"] + [f"| {r['model']} | {g(r['r2'])} | {g(r['lo'])} to {g(r['hi'])} |" for r in rd("srs_core_r2.csv")]
L += ["", "| Quantity | Estimate | Range | n |", "|---|---|---|---|"] + [f"| {r['quantity']} | {('< 0.001 (permutation floor)' if r['quantity'].startswith('permutation P') else p(r['est'])) if ' P' in r['quantity'] or r['quantity'].startswith('P ') or r['quantity'].startswith('permutation P') else g(r['est'], 4)} | {(g(r['lo'], 3) + ' to ' + g(r['hi'], 3)) if r['lo'] not in ('', 'NA') else ''} | {r['n']} |" for r in rd("srs_core_accuracy.csv")]
L += ["", "Permutation P: < 0.001 (floor of 1,000 permutations of sex, BMI and ASD PGS within genotype x cohort); it does not account for choosing the core set.", ""]
L += ["| Factor removed (panel k) | Loss of R2 (x10^-3) | Spread |", "|---|---|---|"] + [f"| {r['factor']} | {1000*float(r['loss_r2']):.1f} | {1000*float(r['lo']):.1f} to {1000*float(r['hi']):.1f} |" for r in rd("srs_core_drop_analysis.csv")]
L += ["", "| BMI slope on SRS (panels l, m) | SD per SD | SE | P | n |", "|---|---|---|---|---|"] + [f"| {r['panel']}: {r['group']} | {g(r['est'])} | {g(r['se'])} | {p(r['p'])} | {r['n']} |" for r in rd("srs_core_bmi_slopes_by_sex_and_pgs.csv")]
L += ["", "| Fifth of the prediction (panel n) | n | SRS beyond benchmark (SD) | SE | Autism diagnosis |", "|---|---|---|---|---|"] + [f"| {r['fifth']} | {r['n']} | {g(r['srs_vs_bench'])} | {g(r['se'])} | {float(r['autism']):.0%} |" for r in rd("srs_core_within_cell_by_fifth.csv")]
L += [f"| top minus bottom | | {g(r['est'])} ({g(r['lo'])} to {g(r['hi'])}) | | |" for r in rd("srs_core_separation.csv") if r["quantity"].startswith("SRS")]
L += ["", "| Core model per CNV | 16p11.2 del | 16p11.2 dup | 22q11.2 del | 22q11.2 dup | Heterogeneity P |", "|---|---|---|---|---|---|"]
pc = rd("srs_core_per_cnv.csv")
for fct in dict.fromkeys(r["factor"] for r in pc):
    rr = {r["locus"]: r for r in pc if r["factor"] == fct}
    L.append(f"| {fct} | " + " | ".join(f"{g(rr[c]['est'])} (P {p(rr[c]['p'])})" for c in ["16p11.2 del", "16p11.2 dup", "22q11.2 del", "22q11.2 dup"]) + f" | {p(rr['16p11.2 del']['p_het'])} |")
L += ["", "Full model (primary record; not drawn): + height, head circumference, childhood-obesity / adult-BMI / height PGS, BMI x CNV.", "",
      "| Full model | Out-of-sample R2 | Spread |", "|---|---|---|"]
L += [f"| {r['quantity'] if r['quantity'] != 'out-of-sample R2' else r['model']} | {g(r['est'])} | {g(r['lo'])} to {g(r['hi'])} |" for r in rd("srs_multimodal_prediction.csv") if r["quantity"] == "out-of-sample R2"]
L += ["", "| Factor removed (full model) | Loss of R2 (x10^-3) | Spread |", "|---|---|---|"] + [f"| {r['factor']} | {1000*float(r['loss_r2']):.1f} | {1000*float(r['lo']):.1f} to {1000*float(r['hi']):.1f} |" for r in rd("srs_multimodal_drop_analysis.csv")]
L += ["", "## Supplement. The same model for autism diagnosis", "",
      "Built by `analysis/A11_asd_multimodal.R` (numbers also in `figures/ASD_multimodal_numbers.txt`). Logistic regression; the paper's diagnosis sample without SSC carriers and "
      "without cohort x CNV cells lacking either outcome; benchmark genotype x cohort + age. G2MH22q records do not say whether a carrier without a recorded diagnosis was evaluated, "
      "and recording differs by cohort.", "", "| Model | Metric | Mean | Spread |", "|---|---|---|---|"]
L += [f"| {r['model']} | {r['metric']} | {g(r['mean'])} | {g(r['lo'])} to {g(r['hi'])} |" for r in rd("asd_multimodal_performance.csv")]
L += ["", "| Model | Factor removed | Loss of AUC | Spread |", "|---|---|---|---|"] + [f"| {r['model']} | {r['factor']} | {g(r['auc_loss'], 4)} | {g(r['auc_loss_lo'], 4)} to {g(r['auc_loss_hi'], 4)} |" for r in rd("asd_multimodal_drop_analysis.csv")]
L += ["", "| Model | Factor | log odds | SE | P | OR |", "|---|---|---|---|---|---|"] + [f"| {r['model']} | {r['factor']} | {g(r['logOR'])} | {g(r['se'])} | {p(r['p'])} | {g(r['OR'], 2)} |" for r in rd("asd_multimodal_coefficients.csv")]
L += [""]
txt = open(MD, encoding="utf-8").read(); txt = txt.split(MARK)[0].rstrip() + "\n\n"
open(MD, "w", encoding="utf-8", newline="\n").write(txt + "\n".join(L) + "\n"); print("written", len(L), "lines")
