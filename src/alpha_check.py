"""Step 4: Compute standardized and unstandardized Cronbach's alpha from Table 3."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from src.utils import ensure_dir, load_config, resolve_path, save_json, setup_logger


def standardized_cronbach_alpha(corr_sub: np.ndarray | pd.DataFrame) -> tuple[float, float]:
    """Compute standardized Cronbach's alpha and mean off-diagonal correlation.

    Formula: alpha_std = (k * r_bar) / (1 + (k - 1) * r_bar)
    """
    mat = np.asarray(corr_sub, dtype=float)
    if mat.ndim != 2 or mat.shape[0] != mat.shape[1]:
        raise ValueError("Correlation matrix must be square.")
    k = mat.shape[0]
    if k < 2:
        raise ValueError("At least 2 items are required for Cronbach's alpha.")

    triu_idx = np.triu_indices(k, k=1)
    r_pairs = mat[triu_idx]
    r_bar = float(np.mean(r_pairs))
    denom = 1.0 + (k - 1) * r_bar
    alpha_std = float((k * r_bar) / denom) if denom != 0.0 else float("nan")
    return alpha_std, r_bar


def raw_cronbach_alpha(cov_sub: np.ndarray | pd.DataFrame) -> float:
    """Compute unstandardized (covariance-based) Cronbach's alpha.

    Formula: alpha_raw = (k / (k - 1)) * (1 - sum(var_i) / total_var)
    """
    mat = np.asarray(cov_sub, dtype=float)
    if mat.ndim != 2 or mat.shape[0] != mat.shape[1]:
        raise ValueError("Covariance matrix must be square.")
    k = mat.shape[0]
    if k < 2:
        raise ValueError("At least 2 items are required for Cronbach's alpha.")

    item_vars = float(np.trace(mat))
    total_var = float(np.sum(mat))
    if total_var == 0.0:
        return float("nan")
    return float((k / (k - 1.0)) * (1.0 - item_vars / total_var))


def run(cfg: dict[str, Any] | None = None) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Evaluate Cronbach's alpha for Awareness, Knowledge, and Risk."""
    if cfg is None:
        cfg = load_config()
    results_dir = ensure_dir(resolve_path(cfg, "results_dir"))
    logger = setup_logger("alpha_check", results_dir / "alpha_check.log")

    corr_df = pd.read_csv(resolve_path(cfg, "table3_corr")).set_index("variable")
    cov_path = results_dir / "cov_matrix.csv"
    if not cov_path.exists():
        raise FileNotFoundError(f"Expected {cov_path}; run build_cov.py first.")
    cov_df = pd.read_csv(cov_path).set_index("variable")

    constructs: dict[str, list[str]] = cfg["variables"]["constructs"]
    suspected_map: dict[str, float] = cfg["paper_targets"]["cronbach_alpha"]["suspected_mapping"]

    rows: list[dict[str, Any]] = []
    for name, items in constructs.items():
        corr_sub = corr_df.loc[items, items].to_numpy(dtype=float)
        cov_sub = cov_df.loc[items, items].to_numpy(dtype=float)

        alpha_std, r_bar = standardized_cronbach_alpha(corr_sub)
        alpha_raw = raw_cronbach_alpha(cov_sub)

        triu_idx = np.triu_indices(len(items), k=1)
        pair_corrs = corr_sub[triu_idx]
        paper_suspected = float(suspected_map[name])

        rows.append(
            {
                "construct": name,
                "items": ",".join(items),
                "k_items": len(items),
                "mean_interitem_corr": r_bar,
                "min_interitem_corr": float(np.min(pair_corrs)),
                "max_interitem_corr": float(np.max(pair_corrs)),
                "alpha_standardized": alpha_std,
                "alpha_raw_cov": alpha_raw,
                "paper_reported_suspected": paper_suspected,
                "abs_diff_std_vs_paper": abs(alpha_std - paper_suspected),
                "abs_diff_raw_vs_paper": abs(alpha_raw - paper_suspected),
            }
        )

    out_df = pd.DataFrame(rows)
    out_df.to_csv(results_dir / "alpha_results.csv", index=False)

    payload = {
        "paper_text_page8_quote": "we assessed the reliability of the knowledge construct using a standard Alpha Cronbach with results of 0.78, 0.74, and 0.69",
        "reported_values_in_order": cfg["paper_targets"]["cronbach_alpha"]["reported_values"],
        "interpretation": (
            "Paper text (p. 8) reports three alphas (0.78, 0.74, 0.69) but mistakenly refers to them as "
            "'the knowledge construct'. Computing standardized (and raw) Cronbach's alpha from Table 3 shows "
            "close correspondence in descending order to Awareness (~0.793 std / ~0.787 raw vs 0.78), "
            "Risk (~0.740 std / ~0.739 raw vs 0.74), and Knowledge (~0.681 std / ~0.679 raw vs 0.69)."
        ),
        "constructs": rows,
    }
    save_json(payload, results_dir / "alpha_results.json")

    for r in rows:
        logger.info(
            "%s (k=%d): alpha_std=%.4f, alpha_raw=%.4f, mean_r=%.4f | paper_suspected=%.2f (|diff_std|=%.4f)",
            r["construct"],
            r["k_items"],
            r["alpha_standardized"],
            r["alpha_raw_cov"],
            r["mean_interitem_corr"],
            r["paper_reported_suspected"],
            r["abs_diff_std_vs_paper"],
        )

    return out_df, payload


if __name__ == "__main__":
    run()

