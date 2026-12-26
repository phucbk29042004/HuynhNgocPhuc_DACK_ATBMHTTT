"""Step 3 (Final Term): Multi-seed 5-fold CV benchmark comparing Linear/SEM vs Modern ML & Hybrid."""

from __future__ import annotations

import time
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.cross_decomposition import PLSRegression
from sklearn.ensemble import ExtraTreesRegressor, GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.utils import ensure_dir, load_config, resolve_path, save_json, setup_logger


def fast_permutation_importance(
    est: BaseEstimator,
    X_test: np.ndarray,
    y_test: np.ndarray,
    n_repeats: int = 5,
    seed: int = 42,
) -> np.ndarray:
    """Compute RMSE-increase permutation importance without per-call sklearn overhead."""
    rng = np.random.default_rng(seed)
    base_rmse = float(np.sqrt(np.mean((y_test - est.predict(X_test)) ** 2)))
    n_features = X_test.shape[1]
    drops = np.zeros(n_features, dtype=float)
    X_perm = X_test.copy()
    for j in range(n_features):
        orig_col = X_perm[:, j].copy()
        acc = 0.0
        for _ in range(n_repeats):
            X_perm[:, j] = rng.permutation(orig_col)
            perm_rmse = float(np.sqrt(np.mean((y_test - est.predict(X_perm)) ** 2)))
            acc += perm_rmse - base_rmse
        X_perm[:, j] = orig_col
        drops[j] = acc / n_repeats
    return drops


class HybridPLSRFRegressor(BaseEstimator, RegressorMixin):
    """Two-stage Hybrid estimator: fits PLS-SEM latent components + RandomForest inside each fold."""

    def __init__(
        self,
        n_components: int = 3,
        n_estimators: int = 200,
        max_depth: int = 5,
        random_state: int = 42,
    ) -> None:
        self.n_components = n_components
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.random_state = random_state

    def fit(self, X: np.ndarray, y: np.ndarray) -> HybridPLSRFRegressor:
        X_arr = np.asarray(X, dtype=float)
        y_arr = np.asarray(y, dtype=float)
        self.scaler_ = StandardScaler()
        X_scaled = self.scaler_.fit_transform(X_arr)
        n_comp = min(self.n_components, X_scaled.shape[1], max(1, X_scaled.shape[0] - 1))
        self.pls_ = PLSRegression(n_components=n_comp)
        X_latent = self.pls_.fit_transform(X_scaled, y_arr)[0]
        X_aug = np.hstack([X_arr, X_latent])
        self.rf_ = RandomForestRegressor(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            random_state=self.random_state,
        )
        self.rf_.fit(X_aug, y_arr)
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        X_arr = np.asarray(X, dtype=float)
        X_scaled = self.scaler_.transform(X_arr)
        X_latent = self.pls_.transform(X_scaled)
        X_aug = np.hstack([X_arr, X_latent])
        return self.rf_.predict(X_aug)


def build_model_registry(
    ml_cfg: dict[str, Any],
    seed: int,
    selected_models: set[str] | None = None,
) -> dict[str, BaseEstimator]:
    """Construct fixed baseline, modern nonlinear, and hybrid estimators for a given seed."""
    m = ml_cfg["models"]
    full = {
        "LinearRegression_Baseline": make_pipeline(StandardScaler(), LinearRegression()),
        "Ridge_Baseline": make_pipeline(StandardScaler(), Ridge(alpha=float(m["ridge_alpha"]))),
        "RandomForest": RandomForestRegressor(
            n_estimators=int(m["rf_n_estimators"]),
            max_depth=int(m["rf_max_depth"]),
            random_state=seed,
        ),
        "GradientBoosting": GradientBoostingRegressor(
            n_estimators=int(m["gbr_n_estimators"]),
            max_depth=int(m["gbr_max_depth"]),
            learning_rate=float(m["gbr_learning_rate"]),
            random_state=seed,
        ),
        "ExtraTrees": ExtraTreesRegressor(
            n_estimators=int(m["et_n_estimators"]),
            max_depth=int(m["et_max_depth"]),
            random_state=seed,
        ),
        "Hybrid_PLS_RF": HybridPLSRFRegressor(
            n_components=int(m["pls_n_components"]),
            n_estimators=int(m["rf_n_estimators"]),
            max_depth=int(m["rf_max_depth"]),
            random_state=seed,
        ),
    }
    if selected_models is None:
        return full
    return {k: v for k, v in full.items() if k in selected_models}


def evaluate_cv_models(
    X_df: pd.DataFrame,
    y_ser: pd.Series,
    ml_cfg: dict[str, Any],
    seeds: list[int],
    n_splits: int,
    compute_importance: bool = False,
    selected_models: set[str] | None = None,
) -> tuple[pd.DataFrame, dict[str, np.ndarray], pd.DataFrame]:
    """Run strict zero-leakage K-fold CV across multiple seeds and collect predictions."""
    X_np = X_df.to_numpy(dtype=float)
    y_np = y_ser.to_numpy(dtype=float)
    feature_names = list(X_df.columns)

    run_rows: list[dict[str, Any]] = []
    oof_store: dict[str, list[np.ndarray]] = {}
    imp_rows: list[dict[str, Any]] = []

    for seed_idx, seed in enumerate(seeds):
        kf = KFold(n_splits=n_splits, shuffle=True, random_state=seed)
        registry = build_model_registry(ml_cfg, seed, selected_models=selected_models)
        for model_name, base_est in registry.items():
            oof_pred = np.zeros_like(y_np, dtype=float)
            t0 = time.perf_counter()
            for fold_idx, (tr_idx, te_idx) in enumerate(kf.split(X_np), start=1):
                est = clone(base_est)
                est.fit(X_np[tr_idx], y_np[tr_idx])
                preds = est.predict(X_np[te_idx])
                oof_pred[te_idx] = preds

                run_rows.append(
                    {
                        "seed": seed,
                        "fold": fold_idx,
                        "model": model_name,
                        "r2": float(r2_score(y_np[te_idx], preds)),
                        "rmse": float(root_mean_squared_error(y_np[te_idx], preds)),
                        "mae": float(mean_absolute_error(y_np[te_idx], preds)),
                    }
                )
                if compute_importance and seed_idx == 0 and model_name in {"RandomForest", "Hybrid_PLS_RF"}:
                    drops = fast_permutation_importance(
                        est,
                        X_np[te_idx],
                        y_np[te_idx],
                        n_repeats=5,
                        seed=seed + fold_idx,
                    )
                    for f_idx, fname in enumerate(feature_names):
                        imp_rows.append(
                            {
                                "seed": seed,
                                "fold": fold_idx,
                                "model": model_name,
                                "feature": fname,
                                "importance_rmse_drop": float(drops[f_idx]),
                            }
                        )
            elapsed = time.perf_counter() - t0
            for row in run_rows[-n_splits:]:
                row["seed_cv_sec"] = round(elapsed, 4)

            oof_store.setdefault(model_name, []).append(oof_pred)

    oof_mean = {k: np.mean(np.vstack(v), axis=0) for k, v in oof_store.items()}
    imp_df = pd.DataFrame(imp_rows)
    return pd.DataFrame(run_rows), oof_mean, imp_df


def paired_bootstrap_ci(
    y_true: np.ndarray,
    pred_baseline: np.ndarray,
    pred_candidate: np.ndarray,
    n_boot: int = 1000,
    seed: int = 42,
) -> dict[str, float]:
    """Compute vectorized paired bootstrap 95% CI for Delta R2 and Delta RMSE."""
    rng = np.random.default_rng(seed)
    n = len(y_true)
    idx = rng.integers(0, n, size=(n_boot, n))
    yt = y_true[idx]
    pb = pred_baseline[idx]
    pc = pred_candidate[idx]

    ss_tot = np.sum((yt - yt.mean(axis=1, keepdims=True)) ** 2, axis=1)
    sse_b = np.sum((yt - pb) ** 2, axis=1)
    sse_c = np.sum((yt - pc) ** 2, axis=1)

    r2_b = 1.0 - sse_b / np.maximum(ss_tot, 1e-12)
    r2_c = 1.0 - sse_c / np.maximum(ss_tot, 1e-12)
    delta_r2 = r2_c - r2_b
    delta_rmse = np.sqrt(sse_c / n) - np.sqrt(sse_b / n)

    obs_dr2 = float(r2_score(y_true, pred_candidate) - r2_score(y_true, pred_baseline))
    obs_drmse = float(root_mean_squared_error(y_true, pred_candidate) - root_mean_squared_error(y_true, pred_baseline))
    p_one_sided = float(np.mean(delta_r2 <= 0.0))

    return {
        "obs_delta_r2": round(obs_dr2, 4),
        "ci95_delta_r2_low": round(float(np.quantile(delta_r2, 0.025)), 4),
        "ci95_delta_r2_high": round(float(np.quantile(delta_r2, 0.975)), 4),
        "obs_delta_rmse": round(obs_drmse, 4),
        "ci95_delta_rmse_low": round(float(np.quantile(delta_rmse, 0.025)), 4),
        "ci95_delta_rmse_high": round(float(np.quantile(delta_rmse, 0.975)), 4),
        "p_boot_r2_not_better": round(p_one_sided, 4),
    }


def run_ablation(
    df: pd.DataFrame,
    target_name: str,
    y_ser: pd.Series,
    constructs: dict[str, list[str]],
    controls: list[str],
    pred_constructs: list[str],
    ml_cfg: dict[str, Any],
) -> list[dict[str, Any]]:
    """Compare feature representations: controls-only vs construct means vs full items vs hybrid."""
    item_cols = [col for c in pred_constructs for col in constructs[c]]
    mean_df = df[controls].copy()
    for c in pred_constructs:
        mean_df[f"{c}_mean"] = df[constructs[c]].mean(axis=1)

    feature_sets = {
        "1_Controls_Only": df[controls],
        "2_Construct_Means_Controls": mean_df,
        "3_All_Items_Controls": df[controls + item_cols],
    }

    seeds = [int(s) for s in ml_cfg["seeds"]]
    n_splits = int(ml_cfg["cv_folds"])
    rows: list[dict[str, Any]] = []

    ablation_models = {"LinearRegression_Baseline", "RandomForest", "Hybrid_PLS_RF"}
    for feat_label, X_sub in feature_sets.items():
        cv_df, oof_map, _ = evaluate_cv_models(
            X_sub,
            y_ser,
            ml_cfg,
            seeds,
            n_splits,
            compute_importance=False,
            selected_models=ablation_models,
        )
        for model_name in ["LinearRegression_Baseline", "RandomForest", "Hybrid_PLS_RF"]:
            sub = cv_df[cv_df["model"] == model_name]
            oof_r2 = float(r2_score(y_ser.to_numpy(dtype=float), oof_map[model_name]))
            oof_rmse = float(root_mean_squared_error(y_ser.to_numpy(dtype=float), oof_map[model_name]))
            rows.append(
                {
                    "target": target_name,
                    "feature_set": feat_label,
                    "n_features": int(X_sub.shape[1]),
                    "model": model_name,
                    "mean_fold_r2": round(float(sub["r2"].mean()), 4),
                    "oof_r2": round(oof_r2, 4),
                    "oof_rmse": round(oof_rmse, 4),
                }
            )
    return rows


def run(cfg: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run controlled multi-seed CV benchmark, paired bootstrap, ablation, and error analysis."""
    if cfg is None:
        cfg = load_config()
    out_dir = ensure_dir(resolve_path(cfg, "hihc_results_dir"))
    logger = setup_logger("hihc_ml", out_dir / "hihc_ml.log")

    hihc_cfg = cfg["hihc"]
    ml_cfg = hihc_cfg["ml"]
    controls = list(hihc_cfg["controls"])
    constructs = {k: list(v) for k, v in hihc_cfg["constructs"].items()}
    seeds = [int(s) for s in ml_cfg["seeds"]]
    n_splits = int(ml_cfg["cv_folds"])
    n_boot = int(ml_cfg["n_bootstrap"])

    df_dedup = pd.read_csv(out_dir / "hihc_dedup_178.csv")
    df_raw = pd.read_csv(out_dir / "hihc_raw_180.csv")

    all_cv_runs: list[pd.DataFrame] = []
    summary_rows: list[dict[str, Any]] = []
    paired_rows: list[dict[str, Any]] = []
    ablation_rows: list[dict[str, Any]] = []
    imp_frames: list[pd.DataFrame] = []
    error_frames: list[pd.DataFrame] = []
    oof_export = df_dedup[controls].copy()

    for dataset_label, df_cur in [("dedup_178", df_dedup), ("raw_180", df_raw)]:
        is_primary = dataset_label == "dedup_178"
        for target_name in ml_cfg["targets"]:
            pred_constructs = list(ml_cfg["predictor_constructs"][target_name])
            item_cols = [col for c in pred_constructs for col in constructs[c]]
            X_df = df_cur[controls + item_cols]
            y_ser = df_cur[constructs[target_name]].mean(axis=1)
            y_np = y_ser.to_numpy(dtype=float)

            cv_df, oof_map, imp_df = evaluate_cv_models(
                X_df,
                y_ser,
                ml_cfg,
                seeds,
                n_splits,
                compute_importance=is_primary,
            )
            cv_df["dataset"] = dataset_label
            cv_df["target"] = target_name
            all_cv_runs.append(cv_df)

            if is_primary and not imp_df.empty:
                imp_df["target"] = target_name
                imp_frames.append(imp_df)

            base_oof = oof_map["LinearRegression_Baseline"]
            for model_name, preds in oof_map.items():
                sub = cv_df[cv_df["model"] == model_name]
                oof_r2 = float(r2_score(y_np, preds))
                oof_rmse = float(root_mean_squared_error(y_np, preds))
                oof_mae = float(mean_absolute_error(y_np, preds))
                summary_rows.append(
                    {
                        "dataset": dataset_label,
                        "target": target_name,
                        "model": model_name,
                        "fold_r2_mean": round(float(sub["r2"].mean()), 4),
                        "fold_r2_sd": round(float(sub["r2"].std(ddof=1)), 4),
                        "oof_r2": round(oof_r2, 4),
                        "oof_rmse": round(oof_rmse, 4),
                        "oof_mae": round(oof_mae, 4),
                        "mean_seed_cv_sec": round(float(sub["seed_cv_sec"].mean()), 4),
                    }
                )
                if is_primary and model_name != "LinearRegression_Baseline":
                    boot = paired_bootstrap_ci(y_np, base_oof, preds, n_boot=n_boot, seed=seeds[0])
                    paired_rows.append({"target": target_name, "candidate_model": model_name, **boot})

            if is_primary:
                oof_export[f"{target_name}_true"] = y_np
                for model_name, preds in oof_map.items():
                    oof_export[f"{target_name}_pred_{model_name}"] = np.round(preds, 4)

                # Pick best modern model by OOF R2 for residual/error analysis
                best_mod = max(oof_map.keys(), key=lambda m: r2_score(y_np, oof_map[m]))
                err_df = pd.DataFrame(
                    {
                        "row_id": np.arange(len(y_np)),
                        "target": target_name,
                        "best_model": best_mod,
                        "y_true": np.round(y_np, 4),
                        "y_pred_linear": np.round(base_oof, 4),
                        "y_pred_best": np.round(oof_map[best_mod], 4),
                        "abs_err_linear": np.round(np.abs(y_np - base_oof), 4),
                        "abs_err_best": np.round(np.abs(y_np - oof_map[best_mod]), 4),
                        "Age": df_cur["Age"].to_numpy(),
                        "Gender": df_cur["Gender"].to_numpy(),
                    }
                ).sort_values("abs_err_best", ascending=False)
                error_frames.append(err_df.head(15))

                ablation_rows.extend(
                    run_ablation(df_cur, target_name, y_ser, constructs, controls, pred_constructs, ml_cfg)
                )

    pd.concat(all_cv_runs, ignore_index=True).to_csv(out_dir / "hihc_cv_runs.csv", index=False)
    summary_df = pd.DataFrame(summary_rows)
    summary_df.to_csv(out_dir / "hihc_model_summary.csv", index=False)
    pd.DataFrame(paired_rows).to_csv(out_dir / "hihc_paired_tests.csv", index=False)
    pd.DataFrame(ablation_rows).to_csv(out_dir / "hihc_ablation.csv", index=False)
    oof_export.to_csv(out_dir / "hihc_oof_predictions.csv", index=False)
    pd.concat(error_frames, ignore_index=True).to_csv(out_dir / "hihc_error_analysis.csv", index=False)

    if imp_frames:
        imp_all = pd.concat(imp_frames, ignore_index=True)
        imp_agg = (
            imp_all.groupby(["target", "model", "feature"], as_index=False)["importance_rmse_drop"]
            .agg(importance_mean="mean", importance_sd="std")
        )
        imp_agg.sort_values(["target", "model", "importance_mean"], ascending=[True, True, False]).to_csv(
            out_dir / "hihc_feature_importance.csv", index=False
        )

    dedup_summary = summary_df[summary_df["dataset"] == "dedup_178"]
    for t in ml_cfg["targets"]:
        sub = dedup_summary[dedup_summary["target"] == t].sort_values("oof_r2", ascending=False)
        top = sub.iloc[0]
        base = sub[sub["model"] == "LinearRegression_Baseline"].iloc[0]
        logger.info(
            "Target %s (n=178) | Baseline OOF R2=%.4f (RMSE=%.4f) | Best %s OOF R2=%.4f (RMSE=%.4f)",
            t,
            base["oof_r2"],
            base["oof_rmse"],
            top["model"],
            top["oof_r2"],
            top["oof_rmse"],
        )

    return {"summary": summary_df.to_dict(orient="records")}


if __name__ == "__main__":
    run()

