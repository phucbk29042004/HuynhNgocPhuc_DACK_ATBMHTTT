"""Automated verification tests for covariance matrix, SEM df=36, Cronbach alpha, and MC seed determinism."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd

from src.alpha_check import raw_cronbach_alpha, standardized_cronbach_alpha
from src.build_cov import build_covariance_matrix
from src.fit_sem import fit_sem_model
from src.simulate import generate_simulated_sample
from src.utils import load_config, resolve_path


def test_covariance_symmetry_and_positive_definite() -> None:
    """Table 3 implied covariance matrix must be symmetric and strictly positive definite."""
    cfg = load_config()
    summary_df = pd.read_csv(resolve_path(cfg, "table3_summary"))
    corr_df = pd.read_csv(resolve_path(cfg, "table3_corr"))
    var_order = cfg["variables"]["order"]
    n_obs = int(cfg["project"]["n_obs"])

    cov_df, _, diag = build_covariance_matrix(summary_df, corr_df, var_order, n_obs)
    assert cov_df.shape == (11, 11)
    assert diag["corr_is_symmetric_tol_1e_12"] is True
    assert diag["cov_is_symmetric_tol_1e_12"] is True
    assert diag["corr_is_positive_definite"] is True
    assert diag["cov_is_positive_definite"] is True
    assert diag["cov_cholesky_succeeded"] is True
    assert diag["cov_min_eigenvalue"] > 0.0


def test_sem_degrees_of_freedom_and_param_count() -> None:
    """Primary SEM specification must yield exactly 66 moments, 30 active params, and df=36."""
    cfg = load_config()
    summary_df = pd.read_csv(resolve_path(cfg, "table3_summary"))
    corr_df = pd.read_csv(resolve_path(cfg, "table3_corr"))
    var_order = cfg["variables"]["order"]
    n_obs = int(cfg["project"]["n_obs"])

    cov_df, _, _ = build_covariance_matrix(summary_df, corr_df, var_order, n_obs)
    res = fit_sem_model(
        spec=cfg["sem"]["primary_spec"],
        cov_df=cov_df,
        n_obs=n_obs,
        solver=cfg["sem"]["solver"],
        compute_delta=False,
    )
    pinfo = res["param_info"]
    assert res["fit_summary"]["converged"] is True
    assert pinfo["observed_moments"] == 66
    assert pinfo["n_active_params"] == 30
    assert pinfo["df"] == 36
    assert res["fit_summary"]["df"] == 36
    assert pinfo["breakdown"]["free_loadings_Lambda"] == 6
    assert pinfo["breakdown"]["error_variances_Theta"] == 9
    assert pinfo["breakdown"]["disturbance_variances_Psi_endo"] == 2
    assert pinfo["breakdown"]["exogenous_variances_Psi_exo"] == 3
    assert pinfo["breakdown"]["exogenous_covariances_Psi_exo"] == 3
    assert pinfo["breakdown"]["structural_paths_Beta"] == 7


def test_cronbach_alpha_known_answers() -> None:
    """Standardized and raw Cronbach's alpha functions must match exact analytical solutions."""
    # Known answer 1: k=3 items with uniform off-diagonal correlation r=0.5
    # alpha_std = (3 * 0.5) / (1 + 2 * 0.5) = 1.5 / 2.0 = 0.75
    corr3 = np.array(
        [
            [1.0, 0.5, 0.5],
            [0.5, 1.0, 0.5],
            [0.5, 0.5, 1.0],
        ]
    )
    alpha_std3, r_bar3 = standardized_cronbach_alpha(corr3)
    assert math.isclose(r_bar3, 0.5, rel_tol=1e-12)
    assert math.isclose(alpha_std3, 0.75, rel_tol=1e-12)

    # Known answer 2: k=2 items with r=0.6 -> alpha_std = (2 * 0.6) / (1 + 0.6) = 1.2 / 1.6 = 0.75
    corr2 = np.array([[1.0, 0.6], [0.6, 1.0]])
    alpha_std2, _ = standardized_cronbach_alpha(corr2)
    assert math.isclose(alpha_std2, 0.75, rel_tol=1e-12)

    # Known answer 3: unstandardized covariance matrix with unequal variances
    # var1=1, var2=4, cov=1 -> trace=5, sum=1+4+2=7 -> alpha_raw = 2*(1 - 5/7) = 4/7
    cov2 = np.array([[1.0, 1.0], [1.0, 4.0]])
    alpha_raw2 = raw_cronbach_alpha(cov2)
    assert math.isclose(alpha_raw2, 4.0 / 7.0, rel_tol=1e-12)


def test_monte_carlo_seed_determinism() -> None:
    """Running simulate with the same seed must produce bit-identical samples and SEM estimates."""
    cfg = load_config()
    summary_df = pd.read_csv(resolve_path(cfg, "table3_summary"))
    corr_df = pd.read_csv(resolve_path(cfg, "table3_corr"))
    var_order = cfg["variables"]["order"]
    likert_items = cfg["variables"]["likert_items"]
    n_obs = int(cfg["project"]["n_obs"])
    seed = int(cfg["monte_carlo"]["seeds"][0])

    cov_df, _, _ = build_covariance_matrix(summary_df, corr_df, var_order, n_obs)
    mean_vec = summary_df.set_index("variable").loc[var_order, "mean"].to_numpy(dtype=float)
    cov_mat = cov_df.to_numpy(dtype=float)

    df_a = generate_simulated_sample(mean_vec, cov_mat, var_order, likert_items, n_obs, seed)
    df_b = generate_simulated_sample(mean_vec, cov_mat, var_order, likert_items, n_obs, seed)
    pd.testing.assert_frame_equal(df_a, df_b)

    # Also verify bounds on Likert items
    for col in likert_items:
        assert df_a[col].min() >= 1.0
        assert df_a[col].max() <= 5.0
        assert np.all(df_a[col] == np.floor(df_a[col]))

    # Fit SEM twice on the same seed output -> identical estimates
    res_a = fit_sem_model(cfg["sem"]["primary_spec"], data_df=df_a, n_obs=n_obs, compute_delta=False)
    res_b = fit_sem_model(cfg["sem"]["primary_spec"], data_df=df_b, n_obs=n_obs, compute_delta=False)
    assert math.isclose(res_a["fit_summary"]["chi2"], res_b["fit_summary"]["chi2"], rel_tol=1e-12)
    pd.testing.assert_frame_equal(res_a["inspect_expected"], res_b["inspect_expected"])

