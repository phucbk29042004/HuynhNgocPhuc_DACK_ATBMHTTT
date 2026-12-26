"""Step 2 (Final Term): Fit empirical SEM baseline on HIHC raw and deduplicated datasets."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import semopy

from src.fit_sem import compute_pclose
from src.utils import ensure_dir, load_config, resolve_path, save_json, setup_logger


def fit_hihc_sem(spec: str, df: pd.DataFrame, solver: str = "SLSQP") -> dict[str, Any]:
    """Fit semopy SEM on individual-level HIHC data and extract fit indices and paths."""
    model = semopy.Model(spec)
    res = model.fit(df, obj="MLW", solver=solver)
    stats_df = semopy.calc_stats(model)
    s_row = stats_df.iloc[0]

    n_obs = len(df)
    chi2_val = float(s_row["chi2"])
    df_val = int(s_row["DoF"])
    fit_summary = {
        "n_obs": n_obs,
        "converged": bool(res.success),
        "f_ml": round(float(res.fun), 6),
        "chi2": round(chi2_val, 4),
        "df": df_val,
        "p_chi2": round(float(s_row["chi2 p-value"]), 4),
        "rmsea": round(float(s_row["RMSEA"]), 4),
        "pclose": round(compute_pclose(chi2_val, df_val, n_obs, use_n_minus_1=True), 4),
        "cfi": round(float(s_row["CFI"]), 4),
        "tli": round(float(s_row["TLI"]), 4),
    }

    inspect_df = model.inspect(std_est=True)
    paths_df = inspect_df[inspect_df["op"] == "~"].copy()
    paths_df = paths_df[["lval", "rval", "Estimate", "Est. Std", "Std. Err", "z-value", "p-value"]].reset_index(
        drop=True
    )
    return {"fit_summary": fit_summary, "paths_df": paths_df}


def run(cfg: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run SEM baseline on both deduplicated (n=178) and raw (n=180) HIHC datasets."""
    if cfg is None:
        cfg = load_config()
    out_dir = ensure_dir(resolve_path(cfg, "hihc_results_dir"))
    logger = setup_logger("hihc_sem", out_dir / "hihc_sem.log")

    sem_cfg = cfg["hihc"]["sem"]
    df_dedup = pd.read_csv(out_dir / "hihc_dedup_178.csv")
    df_raw = pd.read_csv(out_dir / "hihc_raw_180.csv")

    res_dedup = fit_hihc_sem(sem_cfg["spec"], df_dedup, solver=sem_cfg["solver"])
    res_raw = fit_hihc_sem(sem_cfg["spec"], df_raw, solver=sem_cfg["solver"])

    p_dedup = res_dedup["paths_df"].copy()
    p_dedup["dataset"] = "dedup_178"
    p_raw = res_raw["paths_df"].copy()
    p_raw["dataset"] = "raw_180"
    paths_all = pd.concat([p_dedup, p_raw], ignore_index=True)
    paths_all.to_csv(out_dir / "hihc_sem_paths.csv", index=False)

    fit_out = {
        "dedup_178": res_dedup["fit_summary"],
        "raw_180": res_raw["fit_summary"],
    }
    save_json(fit_out, out_dir / "hihc_sem_fit.json")

    logger.info(
        "HIHC SEM (n=178): chi2=%.3f, df=%d, RMSEA=%.4f, CFI=%.4f, TLI=%.4f",
        fit_out["dedup_178"]["chi2"],
        fit_out["dedup_178"]["df"],
        fit_out["dedup_178"]["rmsea"],
        fit_out["dedup_178"]["cfi"],
        fit_out["dedup_178"]["tli"],
    )
    return fit_out


if __name__ == "__main__":
    run()

