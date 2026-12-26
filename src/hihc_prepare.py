"""Step 1 (Final Term): Load, validate, deduplicate, and audit HIHC.sav survey dataset."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pyreadstat

from src.alpha_check import raw_cronbach_alpha, standardized_cronbach_alpha
from src.utils import ensure_dir, load_config, resolve_path, save_json, setup_logger


def compute_sha256(path: Path) -> str:
    """Return uppercase SHA-256 hex digest of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def load_and_validate_hihc(sav_path: Path, expected_cols: list[str]) -> pd.DataFrame:
    """Read SPSS .sav file and validate required columns and absence of missing values."""
    if not sav_path.exists():
        raise FileNotFoundError(f"HIHC dataset not found: {sav_path}")
    df, _ = pyreadstat.read_sav(str(sav_path))
    missing_cols = [c for c in expected_cols if c not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns in HIHC dataset: {missing_cols}")
    if df[expected_cols].isnull().any().any():
        null_counts = df[expected_cols].isnull().sum()
        bad = {k: int(v) for k, v in null_counts.items() if v > 0}
        raise ValueError(f"Unexpected missing values in HIHC dataset: {bad}")
    return df[expected_cols].copy()


def compute_construct_alphas(df: pd.DataFrame, constructs: dict[str, list[str]]) -> pd.DataFrame:
    """Compute standardized and raw Cronbach's alpha for each HIHC construct."""
    rows: list[dict[str, Any]] = []
    for name, items in constructs.items():
        sub = df[items]
        alpha_std, r_bar = standardized_cronbach_alpha(sub.corr().to_numpy())
        alpha_raw = raw_cronbach_alpha(sub.cov().to_numpy())
        rows.append(
            {
                "construct": name,
                "n_items": len(items),
                "mean_item_score": round(float(sub.to_numpy().mean()), 4),
                "sd_mean_score": round(float(sub.mean(axis=1).std(ddof=1)), 4),
                "mean_inter_item_r": round(r_bar, 4),
                "cronbach_alpha_std": round(alpha_std, 4),
                "cronbach_alpha_raw": round(alpha_raw, 4),
            }
        )
    return pd.DataFrame(rows)


def run(cfg: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run HIHC ingestion, SHA-256 verification, duplicate audit, EDA, and alpha checks."""
    if cfg is None:
        cfg = load_config()
    out_dir = ensure_dir(resolve_path(cfg, "hihc_results_dir"))
    logger = setup_logger("hihc_prepare", out_dir / "hihc_prepare.log")

    hihc_cfg = cfg["hihc"]
    sav_path = resolve_path(cfg, "hihc_sav")
    actual_sha = compute_sha256(sav_path)
    expected_sha = str(hihc_cfg["sha256"]).upper()
    sha_match = actual_sha == expected_sha
    if not sha_match:
        raise ValueError(f"SHA-256 mismatch for {sav_path}: got {actual_sha}, expected {expected_sha}")

    controls: list[str] = list(hihc_cfg["controls"])
    constructs: dict[str, list[str]] = {k: list(v) for k, v in hihc_cfg["constructs"].items()}
    all_items = [col for cols in constructs.values() for col in cols]
    expected_cols = controls + all_items

    df_raw = load_and_validate_hihc(sav_path, expected_cols)
    dup_mask = df_raw.duplicated(keep="first")
    n_dups = int(dup_mask.sum())
    df_dedup = df_raw.loc[~dup_mask].reset_index(drop=True)

    df_raw.to_csv(out_dir / "hihc_raw_180.csv", index=False)
    df_dedup.to_csv(out_dir / "hihc_dedup_178.csv", index=False)

    # Save construct means + controls for correlation visualization
    df_scores = df_dedup[controls].copy()
    for name, items in constructs.items():
        df_scores[name] = df_dedup[items].mean(axis=1)
    df_scores.to_csv(out_dir / "hihc_construct_scores_178.csv", index=False)

    alpha_dedup = compute_construct_alphas(df_dedup, constructs)
    alpha_dedup["dataset"] = "dedup_178"
    alpha_raw = compute_construct_alphas(df_raw, constructs)
    alpha_raw["dataset"] = "raw_180"
    alpha_all = pd.concat([alpha_dedup, alpha_raw], ignore_index=True)
    alpha_all.to_csv(out_dir / "hihc_alpha.csv", index=False)

    demographics = {
        col: {str(k): int(v) for k, v in df_dedup[col].value_counts().sort_index().items()}
        for col in controls
    }
    construct_stats = {
        name: {
            "mean": round(float(df_dedup[items].mean(axis=1).mean()), 4),
            "sd": round(float(df_dedup[items].mean(axis=1).std(ddof=1)), 4),
            "min": round(float(df_dedup[items].mean(axis=1).min()), 4),
            "max": round(float(df_dedup[items].mean(axis=1).max()), 4),
            "skew": round(float(df_dedup[items].mean(axis=1).skew()), 4),
        }
        for name, items in constructs.items()
    }

    eda_summary = {
        "sav_path": str(sav_path),
        "sha256": actual_sha,
        "sha256_verified": sha_match,
        "n_raw": int(len(df_raw)),
        "n_duplicates_removed": n_dups,
        "n_dedup": int(len(df_dedup)),
        "n_columns": int(df_raw.shape[1]),
        "missing_values": 0,
        "demographics_dedup": demographics,
        "construct_stats_dedup": construct_stats,
    }
    save_json(eda_summary, out_dir / "hihc_eda.json")
    logger.info(
        "HIHC prepared | sha256_ok=%s | raw=%d | dups=%d | dedup=%d",
        sha_match,
        len(df_raw),
        n_dups,
        len(df_dedup),
    )
    return eda_summary


if __name__ == "__main__":
    run()

