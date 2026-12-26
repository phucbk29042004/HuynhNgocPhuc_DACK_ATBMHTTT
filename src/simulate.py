"""Step 6: Monte Carlo stability & discretization consistency check across fixed seeds.

IMPORTANT: Data are drawn from MVN(mean, cov) derived from Table 3 itself.
This is an internal consistency / discretization sensitivity check, NOT an
independent replication of the raw dataset.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import t as t_dist

from src.fit_sem import fit_sem_model
from src.utils import ensure_dir, load_config, resolve_path, save_json, setup_logger


def generate_simulated_sample(
    mean_vec: np.ndarray,
    cov_mat: np.ndarray,
    var_order: list[str],
    likert_items: list[str],
    n_obs: int,
    seed: int,
    likert_min: int = 1,
    likert_max: int = 5,
) -> pd.DataFrame:
    """Draw n_obs samples from MVN and round/clip Likert items to [1, 5]."""
    rng = np.random.default_rng(seed)
    raw = rng.multivariate_normal(mean=mean_vec, cov=cov_mat, size=n_obs)
    df = pd.DataFrame(raw, columns=var_order)

    # Round and clip Likert items (A1-A4, K1-K2, R1-R3); keep Age & Gender continuous
    for col in likert_items:
        df[col] = np.clip(np.rint(df[col]), likert_min, likert_max).astype(float)
    return df


def summarize_series(values: pd.Series, alpha: float = 0.05) -> dict[str, float]:
    """Compute mean, SD, 95% CI of the mean, and 2.5%-97.5% empirical quantile interval."""
    arr = values.dropna().to_numpy(dtype=float)
    m = len(arr)
    if m == 0:
        return {
            "n_valid": 0,
            "mean": float("nan"),
            "sd": float("nan"),
            "se_mean": float("nan"),
            "ci95_mean_low": float("nan"),
            "ci95_mean_high": float("nan"),
            "q025": float("nan"),
            "q975": float("nan"),
            "min": float("nan"),
            "max": float("nan"),
        }
    mean_val = float(np.mean(arr))
    sd_val = float(np.std(arr, ddof=1)) if m > 1 else 0.0
    se_mean = sd_val / np.sqrt(m)
    t_crit = float(t_dist.ppf(1.0 - alpha / 2.0, df=m - 1)) if m > 1 else float("nan")
    ci_low = mean_val - t_crit * se_mean if m > 1 else mean_val
    ci_high = mean_val + t_crit * se_mean if m > 1 else mean_val
    q025, q975 = np.quantile(arr, [0.025, 0.975])
    return {
        "n_valid": m,
        "mean": mean_val,
        "sd": sd_val,
        "se_mean": float(se_mean),
        "ci95_mean_low": float(ci_low),
        "ci95_mean_high": float(ci_high),
        "q025": float(q025),
        "q975": float(q975),
        "min": float(np.min(arr)),
        "max": float(np.max(arr)),
    }


def run(cfg: dict[str, Any] | None = None) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Run Monte Carlo simulation across all seeds in config.yaml."""
    if cfg is None:
        cfg = load_config()
    results_dir = ensure_dir(resolve_path(cfg, "results_dir"))
    logger = setup_logger("simulate", results_dir / "simulate.log")

    summary_df = pd.read_csv(resolve_path(cfg, "table3_summary")).set_index("variable")
    cov_path = results_dir / "cov_matrix.csv"
    if not cov_path.exists():
        raise FileNotFoundError(f"Expected {cov_path}; run build_cov.py first.")
    cov_df = pd.read_csv(cov_path, index_col="variable")

    var_order: list[str] = cfg["variables"]["order"]
    likert_items: list[str] = cfg["variables"]["likert_items"]
    mean_vec = summary_df.loc[var_order, "mean"].to_numpy(dtype=float)
    cov_mat = cov_df.loc[var_order, var_order].to_numpy(dtype=float)

    mc_cfg = cfg["monte_carlo"]
    n_obs = int(mc_cfg["n_obs"])
    alpha = float(mc_cfg["alpha_level"])
    likert_min = int(mc_cfg["likert_min"])
    likert_max = int(mc_cfg["likert_max"])
    seeds = [int(s) for s in mc_cfg["seeds"]]

    primary_spec = cfg["sem"]["primary_spec"]
    solver = cfg["sem"]["solver"]

    run_records: list[dict[str, Any]] = []
    ceiling_stats: list[dict[str, float]] = []

    for seed in seeds:
        sim_df = generate_simulated_sample(
            mean_vec=mean_vec,
            cov_mat=cov_mat,
            var_order=var_order,
            likert_items=likert_items,
            n_obs=n_obs,
            seed=seed,
            likert_min=likert_min,
            likert_max=likert_max,
        )

        # Track ceiling/clipping proportion on R1 (highest mean=4.528)
        ceiling_stats.append(
            {
                "seed": seed,
                "R1_mean_sim": float(sim_df["R1"].mean()),
                "R1_sd_sim": float(sim_df["R1"].std(ddof=1)),
                "R1_prop_at_5": float((sim_df["R1"] == 5).mean()),
                "A3_prop_at_5": float((sim_df["A3"] == 5).mean()),
            }
        )

        res = fit_sem_model(
            spec=primary_spec,
            data_df=sim_df,
            n_obs=n_obs,
            solver=solver,
            compute_delta=True,
        )
        fit_sum = res["fit_summary"]
        delta_df = res["structural_delta"].set_index("effect")

        rec: dict[str, Any] = {
            "seed": seed,
            "converged": fit_sum["converged"],
            "chi2": fit_sum["chi2"],
            "df": fit_sum["df"],
            "p_chi2": fit_sum["p_chi2"],
            "rmsea": fit_sum["rmsea"],
            "pclose": fit_sum["pclose"],
            "cfi": fit_sum["cfi"],
            "tli": fit_sum["tli"],
        }

        for eff in delta_df.index:
            rec[f"{eff}_std"] = float(delta_df.loc[eff, "est_std"])
            rec[f"{eff}_p_std"] = float(delta_df.loc[eff, "p_std_delta"])
            rec[f"{eff}_p_unstd"] = float(delta_df.loc[eff, "p_unstd"])

        # Hypothesis conclusions matching paper at alpha=0.05
        # Paper: H1 rejected (p>=0.05); H2 accepted (beta>0, p<0.05); H3 accepted (beta>0, p<0.05); H4 accepted (beta>0, p<0.05)
        rec["H1_agree_paper_std_p"] = bool(rec["H1_Awareness_to_Risk_p_std"] >= alpha)
        rec["H2_agree_paper_std_p"] = bool(
            (rec["H2_Awareness_to_Knowledge_std"] > 0) and (rec["H2_Awareness_to_Knowledge_p_std"] < alpha)
        )
        rec["H3_agree_paper_std_p"] = bool(
            (rec["H3_Knowledge_to_Risk_std"] > 0) and (rec["H3_Knowledge_to_Risk_p_std"] < alpha)
        )
        rec["H4_agree_paper_std_p"] = bool(
            (rec["H4_Indirect_Awareness_Knowledge_Risk_std"] > 0)
            and (rec["H4_Indirect_Awareness_Knowledge_Risk_p_std"] < alpha)
        )
        rec["H1_agree_paper_unstd_p"] = bool(rec["H1_Awareness_to_Risk_p_unstd"] >= alpha)
        rec["H2_agree_paper_unstd_p"] = bool(
            (rec["H2_Awareness_to_Knowledge_std"] > 0) and (rec["H2_Awareness_to_Knowledge_p_unstd"] < alpha)
        )
        rec["H3_agree_paper_unstd_p"] = bool(
            (rec["H3_Knowledge_to_Risk_std"] > 0) and (rec["H3_Knowledge_to_Risk_p_unstd"] < alpha)
        )
        rec["H4_agree_paper_unstd_p"] = bool(
            (rec["H4_Indirect_Awareness_Knowledge_Risk_std"] > 0)
            and (rec["H4_Indirect_Awareness_Knowledge_Risk_p_unstd"] < alpha)
        )
        run_records.append(rec)

    runs_df = pd.DataFrame(run_records)
    runs_df.to_csv(results_dir / "mc_runs.csv", index=False)

    # Summarize converged runs (and check convergence rate)
    converged_df = runs_df.loc[runs_df["converged"]].copy()
    metrics = [
        "chi2",
        "p_chi2",
        "rmsea",
        "pclose",
        "cfi",
        "tli",
        "H1_Awareness_to_Risk_std",
        "H1_Awareness_to_Risk_p_std",
        "H2_Awareness_to_Knowledge_std",
        "H2_Awareness_to_Knowledge_p_std",
        "H3_Knowledge_to_Risk_std",
        "H3_Knowledge_to_Risk_p_std",
        "H4_Indirect_Awareness_Knowledge_Risk_std",
        "H4_Indirect_Awareness_Knowledge_Risk_p_std",
        "Age_to_Risk_std",
        "Gender_to_Risk_std",
        "Age_to_Knowledge_std",
        "Gender_to_Knowledge_std",
    ]

    summary_rows = []
    for metric in metrics:
        stats = summarize_series(converged_df[metric], alpha=alpha)
        summary_rows.append({"metric": metric, **stats})
    mc_summary_df = pd.DataFrame(summary_rows)
    mc_summary_df.to_csv(results_dir / "mc_summary.csv", index=False)

    agreement_rates = {
        "n_seeds": len(seeds),
        "n_converged": int(runs_df["converged"].sum()),
        "H1_rejected_rate_std_p": float(converged_df["H1_agree_paper_std_p"].mean()),
        "H2_accepted_pos_rate_std_p": float(converged_df["H2_agree_paper_std_p"].mean()),
        "H3_accepted_pos_rate_std_p": float(converged_df["H3_agree_paper_std_p"].mean()),
        "H4_accepted_pos_rate_std_p": float(converged_df["H4_agree_paper_std_p"].mean()),
        "all_H1_H4_agree_rate_std_p": float(
            (
                converged_df["H1_agree_paper_std_p"]
                & converged_df["H2_agree_paper_std_p"]
                & converged_df["H3_agree_paper_std_p"]
                & converged_df["H4_agree_paper_std_p"]
            ).mean()
        ),
        "H1_rejected_rate_unstd_p": float(converged_df["H1_agree_paper_unstd_p"].mean()),
        "H2_accepted_pos_rate_unstd_p": float(converged_df["H2_agree_paper_unstd_p"].mean()),
        "H3_accepted_pos_rate_unstd_p": float(converged_df["H3_agree_paper_unstd_p"].mean()),
        "H4_accepted_pos_rate_unstd_p": float(converged_df["H4_agree_paper_unstd_p"].mean()),
    }

    ceiling_df = pd.DataFrame(ceiling_stats)
    diagnostics = {
        "note": "Internal consistency / discretization check only; synthetic data generated from Table 3 moments.",
        "seeds": seeds,
        "agreement_rates": agreement_rates,
        "ceiling_effect_summary": {
            "R1_mean_across_seeds": float(ceiling_df["R1_mean_sim"].mean()),
            "R1_sd_across_seeds": float(ceiling_df["R1_sd_sim"].mean()),
            "R1_implied_sd_table3": float(summary_df.loc["R1", "sd_implied"]),
            "R1_mean_prop_clipped_at_5": float(ceiling_df["R1_prop_at_5"].mean()),
            "A3_mean_prop_clipped_at_5": float(ceiling_df["A3_prop_at_5"].mean()),
        },
        "summary": summary_rows,
    }
    save_json(diagnostics, results_dir / "mc_diagnostics.json")

    logger.info(
        "Monte Carlo completed: %d/%d converged | R1 mean prop at ceiling(5)=%.3f (SD %.3f vs Table 3 %.3f)",
        agreement_rates["n_converged"],
        agreement_rates["n_seeds"],
        diagnostics["ceiling_effect_summary"]["R1_mean_prop_clipped_at_5"],
        diagnostics["ceiling_effect_summary"]["R1_sd_across_seeds"],
        diagnostics["ceiling_effect_summary"]["R1_implied_sd_table3"],
    )
    logger.info("Agreement with paper H1-H4 (Delta std p): %s", agreement_rates)

    return runs_df, mc_summary_df, diagnostics


if __name__ == "__main__":
    run()

