"""Step 2 & 3: Fit SEM via semopy ML from covariance matrix and verify parameter count & df=36."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import chi2 as chi2_dist
from scipy.stats import ncx2, norm
import semopy

from src.utils import ensure_dir, load_config, resolve_path, save_json, setup_logger

STRUCTURAL_PATHS = [
    ("Risk", "Awareness", "H1_Awareness_to_Risk"),
    ("Knowledge", "Awareness", "H2_Awareness_to_Knowledge"),
    ("Risk", "Knowledge", "H3_Knowledge_to_Risk"),
    ("Risk", "Age", "Age_to_Risk"),
    ("Risk", "Gender", "Gender_to_Risk"),
    ("Knowledge", "Age", "Age_to_Knowledge"),
    ("Knowledge", "Gender", "Gender_to_Knowledge"),
]


def compute_pclose(chi2_val: float, df: int, n_obs: int, use_n_minus_1: bool = True) -> float:
    """Compute PCLOSE = P(RMSEA <= 0.05) via non-central chi-square distribution."""
    if df <= 0 or n_obs <= 1:
        return float("nan")
    scale = (n_obs - 1) if use_n_minus_1 else n_obs
    ncp = scale * df * (0.05 ** 2)
    return float(1.0 - ncx2.cdf(chi2_val, df, ncp))


def count_model_parameters(model: semopy.Model) -> dict[str, Any]:
    """Count active/fixed parameters by SEM matrix to verify df = 66 - 30 = 36."""
    p_obs = len(model.vars["observed"])
    moments = p_obs * (p_obs + 1) // 2

    active_keys = [k for k, v in model.parameters.items() if v.active]
    fixed_keys = [k for k, v in model.parameters.items() if not v.active]

    mx_names = model.inspect(mode="mx", what="name")
    counts = {
        "free_loadings_Lambda": 0,
        "fixed_loadings_Lambda": 0,
        "error_variances_Theta": 0,
        "disturbance_variances_Psi_endo": 0,
        "exogenous_variances_Psi_exo": 0,
        "exogenous_covariances_Psi_exo": 0,
        "structural_paths_Beta": 0,
        "other_active": 0,
    }

    exo_vars = set(model.vars["exogenous"])
    endo_vars = set(model.vars["endogenous"])

    # Classify each parameter name by matrix location
    counted_active: set[str] = set()
    for name, param in model.parameters.items():
        locs = param.locations
        if not locs:
            continue
        loc = locs[0]
        mx = loc.matrix
        r_idx, c_idx = loc.indices
        if not param.active:
            if hasattr(model, "mx_lambda") and mx is model.mx_lambda:
                counts["fixed_loadings_Lambda"] += 1
            continue

        counted_active.add(name)
        if hasattr(model, "mx_lambda") and mx is model.mx_lambda:
            counts["free_loadings_Lambda"] += 1
        elif hasattr(model, "mx_theta") and mx is model.mx_theta:
            counts["error_variances_Theta"] += 1
        elif hasattr(model, "mx_beta") and mx is model.mx_beta:
            counts["structural_paths_Beta"] += 1
        elif hasattr(model, "mx_psi") and mx is model.mx_psi:
            row_var = model.names_psi[0][r_idx]
            col_var = model.names_psi[1][c_idx]
            if r_idx == c_idx:
                if row_var in exo_vars:
                    counts["exogenous_variances_Psi_exo"] += 1
                elif row_var in endo_vars:
                    counts["disturbance_variances_Psi_endo"] += 1
                else:
                    counts["other_active"] += 1
            else:
                if row_var in exo_vars and col_var in exo_vars:
                    counts["exogenous_covariances_Psi_exo"] += 1
                else:
                    counts["other_active"] += 1
        else:
            counts["other_active"] += 1

    n_active = len(active_keys)
    df = moments - n_active
    return {
        "n_observed_vars": p_obs,
        "observed_moments": moments,
        "n_active_params": n_active,
        "n_fixed_params": len(fixed_keys),
        "fixed_param_names": fixed_keys,
        "df": df,
        "breakdown": counts,
        "breakdown_sum": sum(
            v for k, v in counts.items() if k != "fixed_loadings_Lambda"
        ),
    }


def _extract_structural_vector(model: semopy.Model, theta: np.ndarray) -> np.ndarray:
    """Evaluate unstandardized & standardized structural paths + H4 at parameter vector theta."""
    model.update_matrices(theta)
    _, (_, c_mat) = model.calc_sigma()
    w_cov = c_mat @ model.mx_psi @ c_mat.T
    stds = np.sqrt(np.maximum(np.diag(w_cov), 1e-18))

    inner_names = list(model.names_beta[0])
    name_to_idx = {name: i for i, name in enumerate(inner_names)}

    unstd_vals = []
    std_vals = []
    for lval, rval, _ in STRUCTURAL_PATHS:
        i = name_to_idx[lval]
        j = name_to_idx[rval]
        b = float(model.mx_beta[i, j])
        b_std = float(b * stds[j] / stds[i])
        unstd_vals.append(b)
        std_vals.append(b_std)

    # H4 = (Awareness -> Knowledge) * (Knowledge -> Risk)
    h2_unstd = unstd_vals[1]
    h3_unstd = unstd_vals[2]
    h4_unstd = h2_unstd * h3_unstd

    h2_std = std_vals[1]
    h3_std = std_vals[2]
    h4_std = h2_std * h3_std

    return np.array(unstd_vals + [h4_unstd] + std_vals + [h4_std], dtype=float)


def compute_delta_method_table(
    model: semopy.Model,
    inspect_df: pd.DataFrame,
    eps: float = 1e-6,
) -> pd.DataFrame:
    """Compute Delta-method SE, z, and p-values for standardized estimates and H4."""
    theta_hat = model.param_vals.copy()
    try:
        _, fim_inv = model.calc_fim(inverse=True)
    finally:
        model.update_matrices(theta_hat)

    base_vec = _extract_structural_vector(model, theta_hat)
    n_out = len(base_vec)
    n_theta = len(theta_hat)
    jac = np.zeros((n_out, n_theta), dtype=float)

    for k in range(n_theta):
        step = eps * max(1.0, abs(theta_hat[k]))
        t_plus = theta_hat.copy()
        t_minus = theta_hat.copy()
        t_plus[k] += step
        t_minus[k] -= step
        f_plus = _extract_structural_vector(model, t_plus)
        f_minus = _extract_structural_vector(model, t_minus)
        jac[:, k] = (f_plus - f_minus) / (2.0 * step)

    model.update_matrices(theta_hat)

    vcov_out = jac @ fim_inv @ jac.T
    se_out = np.sqrt(np.maximum(np.diag(vcov_out), 0.0))

    labels = [p[2] for p in STRUCTURAL_PATHS] + ["H4_Indirect_Awareness_Knowledge_Risk"]
    n_paths = len(STRUCTURAL_PATHS)

    # Map semopy expected SE/p for unstandardized direct paths as cross-check
    semopy_map = {}
    for _, row in inspect_df.iterrows():
        if row["op"] == "~":
            semopy_map[(row["lval"], row["rval"])] = row

    rows = []
    for idx, label in enumerate(labels):
        b_unstd = float(base_vec[idx])
        se_unstd = float(se_out[idx])
        z_unstd = b_unstd / se_unstd if se_unstd > 0 else float("nan")
        p_unstd = float(2.0 * (1.0 - norm.cdf(abs(z_unstd)))) if np.isfinite(z_unstd) else float("nan")

        std_idx = n_paths + 1 + idx
        b_std = float(base_vec[std_idx])
        se_std = float(se_out[std_idx])
        z_std = b_std / se_std if se_std > 0 else float("nan")
        p_std = float(2.0 * (1.0 - norm.cdf(abs(z_std)))) if np.isfinite(z_std) else float("nan")

        if idx < n_paths:
            lval, rval, _ = STRUCTURAL_PATHS[idx]
            s_row = semopy_map.get((lval, rval))
            semopy_se = float(s_row["Std. Err"]) if s_row is not None else float("nan")
            semopy_p = float(s_row["p-value"]) if s_row is not None else float("nan")
        else:
            lval, rval = "Risk", "Awareness (via Knowledge)"
            semopy_se = float("nan")
            semopy_p = float("nan")

        rows.append(
            {
                "effect": label,
                "lval": lval,
                "rval": rval,
                "est_unstd": b_unstd,
                "se_unstd_delta": se_unstd,
                "z_unstd": z_unstd,
                "p_unstd": p_unstd,
                "semopy_se_unstd": semopy_se,
                "semopy_p_unstd": semopy_p,
                "est_std": b_std,
                "se_std_delta": se_std,
                "z_std_delta": z_std,
                "p_std_delta": p_std,
            }
        )
    return pd.DataFrame(rows)


def fit_sem_model(
    spec: str,
    cov_df: pd.DataFrame | None = None,
    data_df: pd.DataFrame | None = None,
    n_obs: int = 263,
    solver: str = "SLSQP",
    compute_delta: bool = True,
) -> dict[str, Any]:
    """Fit a semopy SEM model and collect fit indices, param breakdown, and estimates."""
    model = semopy.Model(spec)
    if cov_df is not None:
        res = model.fit(cov=cov_df, n_samples=n_obs, obj="MLW", solver=solver)
    elif data_df is not None:
        res = model.fit(data=data_df, obj="MLW", solver=solver)
        n_obs = int(len(data_df))
    else:
        raise ValueError("Either cov_df or data_df must be provided.")

    param_info = count_model_parameters(model)
    stats_df = semopy.calc_stats(model)

    chi2_val = float(stats_df.loc["Value", "chi2"])
    df_val = int(stats_df.loc["Value", "DoF"])
    p_chi2 = float(stats_df.loc["Value", "chi2 p-value"])
    rmsea_val = float(stats_df.loc["Value", "RMSEA"])
    cfi_val = float(stats_df.loc["Value", "CFI"])
    tli_val = float(stats_df.loc["Value", "TLI"])
    f_ml = float(res.fun)

    chi2_n_minus_1 = (n_obs - 1) * f_ml
    p_chi2_n_minus_1 = float(1.0 - chi2_dist.cdf(chi2_n_minus_1, df_val)) if df_val > 0 else float("nan")
    pclose_n_minus_1 = compute_pclose(chi2_val, df_val, n_obs, use_n_minus_1=True)
    pclose_n = compute_pclose(chi2_val, df_val, n_obs, use_n_minus_1=False)

    inspect_df = model.inspect(std_est=True, information="expected")
    inspect_obs_df = model.inspect(std_est=True, information="observed")

    delta_df = compute_delta_method_table(model, inspect_df) if compute_delta else pd.DataFrame()

    fit_summary = {
        "n_obs": n_obs,
        "solver": solver,
        "converged": bool(res.success),
        "solver_message": str(res.message),
        "n_iterations": int(res.n_it) if res.n_it is not None and np.isfinite(res.n_it) else None,
        "f_ml": f_ml,
        "chi2": chi2_val,
        "df": df_val,
        "p_chi2": p_chi2,
        "chi2_n_minus_1_alt": chi2_n_minus_1,
        "p_chi2_n_minus_1_alt": p_chi2_n_minus_1,
        "chi2_baseline": float(stats_df.loc["Value", "chi2 Baseline"]),
        "df_baseline": int(stats_df.loc["Value", "DoF Baseline"]),
        "rmsea": rmsea_val,
        "pclose": pclose_n_minus_1,
        "pclose_nc_n": pclose_n,
        "cfi": cfi_val,
        "tli": tli_val,
        "gfi": float(stats_df.loc["Value", "GFI"]),
        "agfi": float(stats_df.loc["Value", "AGFI"]),
        "nfi": float(stats_df.loc["Value", "NFI"]),
        "aic": float(stats_df.loc["Value", "AIC"]),
        "bic": float(stats_df.loc["Value", "BIC"]),
        "loglik": float(stats_df.loc["Value", "LogLik"]),
        "fim_warning": bool(getattr(model, "_fim_warn", False)),
    }

    return {
        "model": model,
        "fit_summary": fit_summary,
        "param_info": param_info,
        "stats_df": stats_df,
        "inspect_expected": inspect_df,
        "inspect_observed": inspect_obs_df,
        "structural_delta": delta_df,
    }


def run(cfg: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run primary SEM fit (and fallback alternatives if df != 36)."""
    if cfg is None:
        cfg = load_config()
    results_dir = ensure_dir(resolve_path(cfg, "results_dir"))
    logger = setup_logger("fit_sem", results_dir / "fit_sem.log")

    cov_path = results_dir / "cov_matrix.csv"
    if not cov_path.exists():
        raise FileNotFoundError(f"Expected {cov_path}; run build_cov.py first.")
    cov_df = pd.read_csv(cov_path, index_col="variable")

    n_obs = int(cfg["project"]["n_obs"])
    solver = cfg["sem"]["solver"]
    expected_df = int(cfg["sem"]["expected_df"])
    expected_params = int(cfg["sem"]["expected_free_params"])
    primary_spec = cfg["sem"]["primary_spec"]

    primary_out = fit_sem_model(
        spec=primary_spec,
        cov_df=cov_df,
        n_obs=n_obs,
        solver=solver,
        compute_delta=True,
    )

    # Cross-check optimizer convergence with L-BFGS-B on the exact same primary spec
    lbfgs_check = fit_sem_model(
        spec=primary_spec,
        cov_df=cov_df,
        n_obs=n_obs,
        solver="L-BFGS-B",
        compute_delta=False,
    )
    f_diff_opt = abs(primary_out["fit_summary"]["f_ml"] - lbfgs_check["fit_summary"]["f_ml"])

    fit_sum = primary_out["fit_summary"]
    pinfo = primary_out["param_info"]

    logger.info(
        "Primary SEM converged=%s (%s) | f_ML=%.8f | |f_SLSQP - f_LBFGSB|=%.3e",
        fit_sum["converged"],
        fit_sum["solver_message"],
        fit_sum["f_ml"],
        f_diff_opt,
    )
    logger.info(
        "Moments=%d, ActiveParams=%d (expected=%d), DoF=%d (expected=%d) | Breakdown=%s",
        pinfo["observed_moments"],
        pinfo["n_active_params"],
        expected_params,
        pinfo["df"],
        expected_df,
        pinfo["breakdown"],
    )
    logger.info(
        "Fit indices: chi2=%.4f (df=%d, p=%.4f), RMSEA=%.4f, PCLOSE=%.4f, CFI=%.4f, TLI=%.4f",
        fit_sum["chi2"],
        fit_sum["df"],
        fit_sum["p_chi2"],
        fit_sum["rmsea"],
        fit_sum["pclose"],
        fit_sum["cfi"],
        fit_sum["tli"],
    )

    primary_out["structural_delta"].to_csv(results_dir / "sem_structural_paths.csv", index=False)
    primary_out["inspect_expected"].to_csv(results_dir / "sem_all_params.csv", index=False)
    primary_out["inspect_observed"].to_csv(results_dir / "sem_all_params_obs_fim.csv", index=False)
    primary_out["stats_df"].to_csv(results_dir / "sem_fit_stats.csv", index=False)

    payload: dict[str, Any] = {
        "primary_spec_name": "primary_spec",
        "df_matches_expected_36": bool(pinfo["df"] == expected_df and pinfo["n_active_params"] == expected_params),
        "optimizer_crosscheck_lbfgsb_f_ml_diff": f_diff_opt,
        "lbfgsb_converged": lbfgs_check["fit_summary"]["converged"],
        "fit_summary": fit_sum,
        "param_info": pinfo,
        "structural_paths": primary_out["structural_delta"].to_dict(orient="records"),
        "alternatives_triggered": False,
        "alternatives": {},
    }

    # Pre-registered fallback if df != 36
    if pinfo["df"] != expected_df:
        logger.warning(
            "Actual df=%d differs from expected df=%d; running pre-registered alternatives!",
            pinfo["df"],
            expected_df,
        )
        payload["alternatives_triggered"] = True
        alt_rows = []
        for alt_name, alt_spec in cfg["sem"]["alternative_specs"].items():
            alt_res = fit_sem_model(
                spec=alt_spec,
                cov_df=cov_df,
                n_obs=n_obs,
                solver=solver,
                compute_delta=True,
            )
            alt_res["structural_delta"].to_csv(
                results_dir / f"sem_structural_paths_{alt_name}.csv", index=False
            )
            payload["alternatives"][alt_name] = {
                "fit_summary": alt_res["fit_summary"],
                "param_info": alt_res["param_info"],
                "structural_paths": alt_res["structural_delta"].to_dict(orient="records"),
            }
            alt_rows.append({"model": alt_name, **alt_res["fit_summary"]})
        pd.DataFrame([{"model": "primary_spec", **fit_sum}] + alt_rows).to_csv(
            results_dir / "sem_all_specs_comparison.csv", index=False
        )

    save_json(payload, results_dir / "sem_fit_stats.json")
    save_json(pinfo, results_dir / "sem_param_count.json")

    for row in payload["structural_paths"]:
        logger.info(
            "Path %-36s | std=%.4f (Delta SE=%.4f, p=%.4f) | unstd=%.4f (SE=%.4f, p=%.4f)",
            row["effect"],
            row["est_std"],
            row["se_std_delta"],
            row["p_std_delta"],
            row["est_unstd"],
            row["se_unstd_delta"],
            row["p_unstd"],
        )

    return payload


if __name__ == "__main__":
    run()

