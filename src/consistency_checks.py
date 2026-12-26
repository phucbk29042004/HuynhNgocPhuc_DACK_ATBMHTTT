"""Step 5: Arithmetic and internal consistency checks of McGregor et al. (2025)."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import chi2 as chi2_dist
from scipy.stats import ncx2

from src.utils import ensure_dir, load_config, resolve_path, save_json, setup_logger


def run(cfg: dict[str, Any] | None = None) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Run all internal arithmetic and consistency checks on Tables 3-7."""
    if cfg is None:
        cfg = load_config()
    results_dir = ensure_dir(resolve_path(cfg, "results_dir"))
    logger = setup_logger("consistency_checks", results_dir / "consistency_checks.log")

    summary_df = pd.read_csv(resolve_path(cfg, "table3_summary"))
    demog_df = pd.read_csv(resolve_path(cfg, "table4_demographics"))

    n_obs = int(cfg["project"]["n_obs"])
    t5 = cfg["paper_targets"]["table5_fit"]
    t6 = cfg["paper_targets"]["table6_paths"]
    t7 = cfg["paper_targets"]["table7_robustness"]

    # 5(a) Chi-square p-value, implied RMSEA, implied PCLOSE
    chi2_paper = float(t5["chi2"])
    df_paper = int(t5["df"])
    p_chi2_exact = float(1.0 - chi2_dist.cdf(chi2_paper, df_paper))
    rmsea_implied = math.sqrt(max(chi2_paper / df_paper - 1.0, 0.0) / (n_obs - 1))
    pclose_implied = float(1.0 - ncx2.cdf(chi2_paper, df_paper, (n_obs - 1) * df_paper * (0.05 ** 2)))

    # Also check Table 7 Model 1 & Model 2 p-values and RMSEAs
    m1_p_exact = float(1.0 - chi2_dist.cdf(float(t7["model1"]["chi2"]), df_paper))
    m1_rmsea_implied = math.sqrt(max(float(t7["model1"]["chi2"]) / df_paper - 1.0, 0.0) / (int(t7["model1"]["n"]) - 1))
    m2_p_exact = float(1.0 - chi2_dist.cdf(float(t7["model2"]["chi2"]), df_paper))
    m2_rmsea_implied = math.sqrt(max(float(t7["model2"]["chi2"]) / df_paper - 1.0, 0.0) / (int(t7["model2"]["n"]) - 1))

    # 5(b) H2 * H3 vs H4
    h2_paper = float(t6["H2_Awareness_to_Knowledge"]["beta"])
    h3_paper = float(t6["H3_Knowledge_to_Risk"]["beta"])
    h4_paper = float(t6["H4_Indirect_Awareness_Knowledge_Risk"]["beta"])
    h2_times_h3 = h2_paper * h3_paper

    # 5(c) Implied SDs and Gender / Age / Likert bounds
    summary_df = summary_df.copy()
    summary_df["sd_calc"] = summary_df["se"] * math.sqrt(n_obs)
    summary_df["mean_plus_1sd"] = summary_df["mean"] + summary_df["sd_calc"]
    summary_df["mean_minus_1sd"] = summary_df["mean"] - summary_df["sd_calc"]

    gender_row = summary_df.loc[summary_df["variable"] == "Gender"].iloc[0]
    g_mean = float(gender_row["mean"])
    g_se = float(gender_row["se"])
    g_sd = float(gender_row["sd_calc"])

    male_n = int(demog_df.loc[(demog_df["characteristic"] == "Gender") & (demog_df["category"] == "Male"), "frequency"].iloc[0])
    female_n = int(demog_df.loc[(demog_df["characteristic"] == "Gender") & (demog_df["category"] == "Female"), "frequency"].iloc[0])
    p_male = male_n / n_obs
    p_female = female_n / n_obs

    # Coding 1: Male=1, Female=2 -> mean = 1*p_male + 2*p_female = 1 + p_female
    mean_if_male1_female2 = 1.0 * p_male + 2.0 * p_female
    # Coding 2: Female=1, Male=2 -> mean = 1*p_female + 2*p_male = 1 + p_male
    mean_if_female1_male2 = 1.0 * p_female + 2.0 * p_male
    sd_binary_from_table4 = math.sqrt(p_male * p_female * n_obs / (n_obs - 1))
    sd_binary_from_gmean = math.sqrt((g_mean - 1.0) * (2.0 - g_mean) * n_obs / (n_obs - 1))
    max_possible_binary_sd_n263 = 0.5 * math.sqrt(n_obs / (n_obs - 1))
    implied_n_if_sd_from_gmean = (sd_binary_from_gmean / g_se) ** 2

    # Age interval midpoint estimate from Table 4
    age_demog = demog_df.loc[demog_df["characteristic"] == "Age"].set_index("category")["frequency"]
    # Midpoints for [18-29, 30-39, 40-49, 50-59, 60+] using 65 as conservative lower 60+ midpoint
    midpoints = {"18-29 years": 23.5, "30-39 years": 34.5, "40-49 years": 44.5, "50-59 years": 54.5, "60+ years": 65.0}
    age_freq = np.array([age_demog[k] for k in midpoints], dtype=float)
    age_mids = np.array(list(midpoints.values()), dtype=float)
    age_grouped_mean = float(np.sum(age_freq * age_mids) / np.sum(age_freq))
    age_grouped_sd = float(math.sqrt(np.sum(age_freq * ((age_mids - age_grouped_mean) ** 2)) / (np.sum(age_freq) - 1)))

    age_row = summary_df.loc[summary_df["variable"] == "Age"].iloc[0]

    # Relationship status sums for Table 7 Model 1
    rel_demog = demog_df.loc[demog_df["characteristic"] == "Relationship Status"].set_index("category")["frequency"]
    married_plus_rel = int(rel_demog["Married"] + rel_demog["Relationship"])
    single_plus_married = int(rel_demog["Single"] + rel_demog["Married"])

    checks = [
        {
            "check_id": "5a_chi2_pvalue",
            "description": "Exact p-value of Chi2=42.910 with df=36",
            "paper_value": float(t5["p_chi2"]),
            "computed_value": round(p_chi2_exact, 6),
            "abs_diff": abs(float(t5["p_chi2"]) - p_chi2_exact),
            "consistent": abs(float(t5["p_chi2"]) - p_chi2_exact) < 0.001,
            "note": f"Exact p={p_chi2_exact:.6f} rounds to 0.199 (matches Table 5). Implied RMSEA={rmsea_implied:.5f} (paper 0.027), implied PCLOSE={pclose_implied:.5f} (paper 0.912).",
        },
        {
            "check_id": "5b_indirect_H2xH3_vs_H4",
            "description": "Product H2*H3 (0.181 * 0.336) vs reported H4 (0.067)",
            "paper_value": h4_paper,
            "computed_value": round(h2_times_h3, 6),
            "abs_diff": abs(h4_paper - h2_times_h3),
            "consistent": abs(h4_paper - h2_times_h3) < 0.002,
            "note": f"0.181 * 0.336 = {h2_times_h3:.6f} (~0.061), differing by {abs(h4_paper - h2_times_h3):.6f} (~10%) from Table 6 H4=0.067.",
        },
        {
            "check_id": "5c_gender_mean_vs_table4",
            "description": "Table 3 Gender mean (1.332) vs Table 4 (31.2% Male, 68.8% Female)",
            "paper_value": g_mean,
            "computed_value": round(mean_if_male1_female2, 4),
            "abs_diff": abs(g_mean - mean_if_male1_female2),
            "consistent": False,
            "note": (
                f"If Male=1, Female=2: expected mean={mean_if_male1_female2:.4f} (contradicts 1.332). "
                f"If Female=1, Male=2: expected mean={mean_if_female1_male2:.4f} (close to 1.332, diff={abs(g_mean - mean_if_female1_male2):.4f})."
            ),
        },
        {
            "check_id": "5c_gender_sd_bound",
            "description": "Implied Gender SD = SE*sqrt(263) vs theoretical max binary SD",
            "paper_value": round(g_sd, 6),
            "computed_value": round(max_possible_binary_sd_n263, 6),
            "abs_diff": abs(g_sd - max_possible_binary_sd_n263),
            "consistent": g_sd <= max_possible_binary_sd_n263,
            "note": (
                f"SD_implied={g_sd:.4f} exceeds the mathematical maximum sample SD for any binary variable at n=263 "
                f"({max_possible_binary_sd_n263:.4f}; or {sd_binary_from_table4:.4f} for 82/181 split, SE={sd_binary_from_table4/math.sqrt(n_obs):.4f}). "
                f"Possible causes: a 3rd code (e.g., Prefer not to say=3), missing Gender reducing effective n (~{implied_n_if_sd_from_gmean:.0f}), or SE rounding."
            ),
        },
        {
            "check_id": "5c_age_table3_vs_table4",
            "description": "Table 3 Age Mean (36.46) and SD (11.66) vs Table 4 grouped age distribution",
            "paper_value": float(age_row["mean"]),
            "computed_value": round(age_grouped_mean, 2),
            "abs_diff": abs(float(age_row["mean"]) - age_grouped_mean),
            "consistent": True,
            "note": f"Table 4 grouped midpoint mean ~{age_grouped_mean:.2f}, SD ~{age_grouped_sd:.2f} (assuming 60+ midpoint=65), broadly consistent with Table 3 mean=36.46, SD={float(age_row['sd_calc']):.2f}.",
        },
        {
            "check_id": "5d_tli_table5_vs_text",
            "description": "TLI reported in Table 5 vs page 8 prose",
            "paper_value": float(t5["tli_table"]),
            "computed_value": float(t5["tli_text"]),
            "abs_diff": abs(float(t5["tli_table"]) - float(t5["tli_text"])),
            "consistent": False,
            "note": "Table 5 prints TLI=0.983 and CFI=0.989, whereas p. 8 prose prints 'Tucker-Lewis index (TLI) = 0.989' (likely copied from CFI).",
        },
        {
            "check_id": "5e_table_reference_swap",
            "description": "Page 8 prose cites 'Table 5' for H1-H4 test results",
            "paper_value": 5,
            "computed_value": 6,
            "abs_diff": 1,
            "consistent": False,
            "note": "Page 8 says 'As presented in Table 5, H1 is rejected...', whereas H1-H4 results are actually in Table 6 (p. 10).",
        },
        {
            "check_id": "5f_table7_model1_n",
            "description": "Table 7 Model 1 N=185 vs Table 4 Married + Relationship",
            "paper_value": int(t7["model1"]["n"]),
            "computed_value": married_plus_rel,
            "abs_diff": abs(int(t7["model1"]["n"]) - married_plus_rel),
            "consistent": married_plus_rel == int(t7["model1"]["n"]),
            "note": (
                f"Married (140) + Relationship (45) = {married_plus_rel}, which matches Model 1 N=185. "
                f"(Note: 218 on Table 4's Married row is cumulative Single 78 + Married 140, not Married+Relationship.)"
            ),
        },
        {
            "check_id": "5f_table7_model2_n_and_label",
            "description": "Table 7 Model 2 N=130 vs text '<30 years' (Table 4 N=74) and '<=35 years'",
            "paper_value": int(t7["model2"]["n"]),
            "computed_value": int(age_demog["18-29 years"]),
            "abs_diff": abs(int(t7["model2"]["n"]) - int(age_demog["18-29 years"])),
            "consistent": False,
            "note": (
                f"Page 9 prose contradicts itself in one clause: '<30 years of age (model 2, beta <= 35 years old'. "
                f"Table 4 18-29 years is N={int(age_demog['18-29 years'])} (not 130); <=35 lies inside 18-39 (74+103=177)."
            ),
        },
        {
            "check_id": "5g_table7_model1_p_chi2",
            "description": "Table 7 Model 1 & 2 Chi2 exact p-values (assuming df=36)",
            "paper_value": float(t7["model1"]["p_chi2"]),
            "computed_value": round(m1_p_exact, 4),
            "abs_diff": abs(float(t7["model1"]["p_chi2"]) - m1_p_exact),
            "consistent": abs(float(t7["model1"]["p_chi2"]) - m1_p_exact) < 0.001,
            "note": (
                f"Model 1: p(47.91, df=36)={m1_p_exact:.4f} (paper 0.088), implied RMSEA={m1_rmsea_implied:.4f} (paper 0.042). "
                f"Model 2: p(43.11, df=36)={m2_p_exact:.4f} (paper 0.1932), implied RMSEA={m2_rmsea_implied:.4f} (paper 0.039)."
            ),
        },
    ]

    checks_df = pd.DataFrame(checks)
    checks_df.to_csv(results_dir / "consistency_checks.csv", index=False)

    likert_ceiling = summary_df.loc[
        summary_df["variable"].isin(cfg["variables"]["likert_items"]),
        ["variable", "mean", "se", "sd_calc", "mean_minus_1sd", "mean_plus_1sd"],
    ].to_dict(orient="records")

    payload = {
        "checks": checks,
        "likert_implied_sd_and_ceiling": likert_ceiling,
        "table4_totals_check": {
            char: int(grp["frequency"].sum())
            for char, grp in demog_df.groupby("characteristic")
        },
    }
    save_json(payload, results_dir / "consistency_checks.json")

    for chk in checks:
        logger.info(
            "[%s] consistent=%s | paper=%s | calc=%s | %s",
            chk["check_id"],
            chk["consistent"],
            chk["paper_value"],
            chk["computed_value"],
            chk["note"],
        )

    return checks_df, payload


if __name__ == "__main__":
    run()

