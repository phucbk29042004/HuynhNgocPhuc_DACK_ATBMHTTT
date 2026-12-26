"""Step 1: Construct covariance matrix from Table 3 summary statistics and verify properties."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.utils import ensure_dir, load_config, resolve_path, save_json, setup_logger


def build_covariance_matrix(
    summary_df: pd.DataFrame,
    corr_df: pd.DataFrame,
    var_order: list[str],
    n_obs: int,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Build Cov(i, j) = r(i, j) * SD(i) * SD(j) without silent modification.

    Returns (cov_df, corr_aligned_df, diagnostics).
    """
    summary = summary_df.set_index("variable").loc[var_order].copy()
    corr_aligned = corr_df.set_index("variable").loc[var_order, var_order].astype(float)

    se_vals = summary["se"].to_numpy(dtype=float)
    sd_calc = se_vals * math.sqrt(n_obs)

    # Check if stored sd_implied matches SD = SE * sqrt(n_obs)
    sd_max_diff = 0.0
    if "sd_implied" in summary.columns:
        sd_stored = summary["sd_implied"].to_numpy(dtype=float)
        sd_max_diff = float(np.max(np.abs(sd_calc - sd_stored)))

    corr_mat = corr_aligned.to_numpy(dtype=float)
    cov_mat = np.outer(sd_calc, sd_calc) * corr_mat

    corr_asym = float(np.max(np.abs(corr_mat - corr_mat.T)))
    cov_asym = float(np.max(np.abs(cov_mat - cov_mat.T)))

    # Symmetrize only within floating-point check or report exact raw eigenvalues?
    # Since table3_corr.csv is symmetric, cov_mat should be symmetric to machine eps.
    corr_eigs = np.linalg.eigvalsh(0.5 * (corr_mat + corr_mat.T))
    cov_eigs = np.linalg.eigvalsh(0.5 * (cov_mat + cov_mat.T))

    corr_is_pd = bool(np.all(corr_eigs > 0.0))
    cov_is_pd = bool(np.all(cov_eigs > 0.0))

    cholesky_ok = False
    cholesky_error = None
    try:
        np.linalg.cholesky(cov_mat)
        cholesky_ok = True
    except np.linalg.LinAlgError as exc:
        cholesky_error = str(exc)

    cov_df = pd.DataFrame(cov_mat, index=var_order, columns=var_order)

    diagnostics: dict[str, Any] = {
        "n_obs": n_obs,
        "variables": var_order,
        "sd_implied_max_diff_vs_csv": sd_max_diff,
        "corr_symmetry_max_abs_diff": corr_asym,
        "cov_symmetry_max_abs_diff": cov_asym,
        "corr_is_symmetric_tol_1e_12": bool(corr_asym <= 1e-12),
        "cov_is_symmetric_tol_1e_12": bool(cov_asym <= 1e-12),
        "corr_min_eigenvalue": float(corr_eigs.min()),
        "corr_max_eigenvalue": float(corr_eigs.max()),
        "corr_condition_number": float(corr_eigs.max() / corr_eigs.min()) if corr_eigs.min() > 0 else float("inf"),
        "corr_is_positive_definite": corr_is_pd,
        "cov_min_eigenvalue": float(cov_eigs.min()),
        "cov_max_eigenvalue": float(cov_eigs.max()),
        "cov_condition_number": float(cov_eigs.max() / cov_eigs.min()) if cov_eigs.min() > 0 else float("inf"),
        "cov_is_positive_definite": cov_is_pd,
        "cov_cholesky_succeeded": cholesky_ok,
        "cov_cholesky_error": cholesky_error,
        "corr_eigenvalues": [float(x) for x in corr_eigs],
        "cov_eigenvalues": [float(x) for x in cov_eigs],
        "sd_by_var": {v: float(s) for v, s in zip(var_order, sd_calc)},
    }
    return cov_df, corr_aligned, diagnostics


def run(cfg: dict[str, Any] | None = None) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Execute covariance matrix construction and persist results."""
    if cfg is None:
        cfg = load_config()
    results_dir = ensure_dir(resolve_path(cfg, "results_dir"))
    logger = setup_logger("build_cov", results_dir / "build_cov.log")

    summary_df = pd.read_csv(resolve_path(cfg, "table3_summary"))
    corr_df = pd.read_csv(resolve_path(cfg, "table3_corr"))
    var_order: list[str] = cfg["variables"]["order"]
    n_obs = int(cfg["project"]["n_obs"])

    cov_df, _, diagnostics = build_covariance_matrix(summary_df, corr_df, var_order, n_obs)

    cov_out = results_dir / "cov_matrix.csv"
    cov_df.to_csv(cov_out, index_label="variable")
    save_json(diagnostics, results_dir / "cov_diagnostics.json")

    logger.info("Constructed %dx%d covariance matrix for n=%d.", cov_df.shape[0], cov_df.shape[1], n_obs)
    logger.info(
        "Symmetry max |Cov - Cov.T| = %.3e (pass=%s)",
        diagnostics["cov_symmetry_max_abs_diff"],
        diagnostics["cov_is_symmetric_tol_1e_12"],
    )
    logger.info(
        "Corr PD=%s (min eig=%.6f), Cov PD=%s (min eig=%.6f), Cholesky=%s",
        diagnostics["corr_is_positive_definite"],
        diagnostics["corr_min_eigenvalue"],
        diagnostics["cov_is_positive_definite"],
        diagnostics["cov_min_eigenvalue"],
        diagnostics["cov_cholesky_succeeded"],
    )
    return cov_df, diagnostics


if __name__ == "__main__":
    run()

