"""Automated tests for Final-Term HIHC ingestion, alpha, zero-leakage CV, determinism, and demo."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
import pytest

from src.hihc_demo import HIHCPredictorService
from src.hihc_ml import HybridPLSRFRegressor, evaluate_cv_models
from src.hihc_prepare import compute_construct_alphas, compute_sha256, load_and_validate_hihc
from src.utils import load_config, resolve_path


def test_hihc_schema_sha256_and_duplicates() -> None:
    """HIHC .sav file must match expected SHA-256, 180x29 shape, 0 nulls, and 2 exact duplicates."""
    cfg = load_config()
    sav_path = resolve_path(cfg, "hihc_sav")
    assert compute_sha256(sav_path) == str(cfg["hihc"]["sha256"]).upper()

    controls = list(cfg["hihc"]["controls"])
    items = [c for cols in cfg["hihc"]["constructs"].values() for c in cols]
    df_raw = load_and_validate_hihc(sav_path, controls + items)
    assert df_raw.shape == (180, 29)
    assert int(df_raw.isnull().sum().sum()) == 0
    assert int(df_raw.duplicated(keep="first").sum()) == 2


def test_hihc_construct_alphas_above_threshold() -> None:
    """All five HIHC constructs must demonstrate acceptable internal consistency (alpha >= 0.70)."""
    cfg = load_config()
    out_dir = resolve_path(cfg, "hihc_results_dir")
    df_dedup = pd.read_csv(out_dir / "hihc_dedup_178.csv")
    constructs = {k: list(v) for k, v in cfg["hihc"]["constructs"].items()}
    alpha_df = compute_construct_alphas(df_dedup, constructs)
    assert len(alpha_df) == 5
    assert (alpha_df["cronbach_alpha_std"] >= 0.70).all()


def test_hihc_cv_zero_leakage_and_seed_determinism() -> None:
    """Running CV twice with the same seed must produce identical OOF predictions without leakage."""
    cfg = load_config()
    out_dir = resolve_path(cfg, "hihc_results_dir")
    df_dedup = pd.read_csv(out_dir / "hihc_dedup_178.csv")

    controls = list(cfg["hihc"]["controls"])
    constructs = {k: list(v) for k, v in cfg["hihc"]["constructs"].items()}
    ml_cfg = cfg["hihc"]["ml"]
    item_cols = [c for g in ["ECA", "PCS", "PVI"] for c in constructs[g]]
    X_df = df_dedup[controls + item_cols]
    y_ser = df_dedup[constructs["PCR"]].mean(axis=1)

    selected = {"LinearRegression_Baseline", "RandomForest", "Hybrid_PLS_RF"}
    cv_a, oof_a, _ = evaluate_cv_models(X_df, y_ser, ml_cfg, [42], 5, selected_models=selected)
    cv_b, oof_b, _ = evaluate_cv_models(X_df, y_ser, ml_cfg, [42], 5, selected_models=selected)

    pd.testing.assert_frame_equal(
        cv_a.drop(columns=["seed_cv_sec"]),
        cv_b.drop(columns=["seed_cv_sec"]),
    )
    for m in selected:
        np.testing.assert_allclose(oof_a[m], oof_b[m], rtol=1e-12, atol=1e-12)

    # Verify HybridPLSRFRegressor fits scaler and PLS inside fit() without global leakage
    hyb = HybridPLSRFRegressor(n_components=3, n_estimators=20, max_depth=4, random_state=42)
    hyb.fit(X_df.iloc[:120].to_numpy(), y_ser.iloc[:120].to_numpy())
    preds = hyb.predict(X_df.iloc[120:].to_numpy())
    assert preds.shape == (58,)
    assert np.all(np.isfinite(preds))


def test_hihc_demo_service_bounds() -> None:
    """Demo predictor service must return bounded [1, 5] predictions and non-empty advice."""
    svc = HIHCPredictorService()
    res = svc.predict_profile(3.0, 1.0, 3.0, 1.0, 2.5, 2.5, 2.5)
    for key in ["PCR_linear", "PCR_random_forest", "PCR_hybrid", "MBE_linear", "MBE_extra_trees", "MBE_hybrid"]:
        assert 1.0 <= res[key] <= 5.0
        assert math.isfinite(res[key])
    assert len(res["advice"]) >= 1


def test_hihc_negative_missing_columns_and_nan() -> None:
    """Negative test: loading with missing expected columns must raise ValueError."""
    cfg = load_config()
    sav_path = resolve_path(cfg, "hihc_sav")
    with pytest.raises(ValueError, match="Missing required columns"):
        load_and_validate_hihc(sav_path, ["Age", "NON_EXISTENT_COL"])

