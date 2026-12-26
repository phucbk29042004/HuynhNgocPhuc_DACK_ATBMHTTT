"""Single-command orchestrator running the entire approximate replication pipeline."""

from __future__ import annotations

import platform
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src import alpha_check, build_cov, build_replication_map, consistency_checks, fit_sem, simulate
from src.utils import ensure_dir, load_config, resolve_path, save_json, setup_logger


def run_pipeline(config_path: str | None = None) -> dict[str, Any]:
    """Execute all replication stages in fixed order and record timing & metadata."""
    t_start = time.perf_counter()
    cfg = load_config(config_path)
    results_dir = ensure_dir(resolve_path(cfg, "results_dir"))
    logger = setup_logger("run_all", results_dir / "run_log.txt")

    # Save exact configuration snapshot for reproducibility
    shutil.copy2(cfg["_config_path"], results_dir / "config_snapshot.yaml")

    logger.info("Starting approximate replication pipeline | n=%s | config=%s", cfg["project"]["n_obs"], cfg["_config_path"])

    timings: dict[str, float] = {}

    t0 = time.perf_counter()
    _, cov_diag = build_cov.run(cfg)
    timings["build_cov_sec"] = round(time.perf_counter() - t0, 4)

    t0 = time.perf_counter()
    sem_res = fit_sem.run(cfg)
    timings["fit_sem_sec"] = round(time.perf_counter() - t0, 4)

    t0 = time.perf_counter()
    _, alpha_res = alpha_check.run(cfg)
    timings["alpha_check_sec"] = round(time.perf_counter() - t0, 4)

    t0 = time.perf_counter()
    _, cons_res = consistency_checks.run(cfg)
    timings["consistency_checks_sec"] = round(time.perf_counter() - t0, 4)

    t0 = time.perf_counter()
    _, _, mc_diag = simulate.run(cfg)
    timings["simulate_mc_30seeds_sec"] = round(time.perf_counter() - t0, 4)

    t0 = time.perf_counter()
    build_replication_map.run(cfg)
    timings["build_replication_map_sec"] = round(time.perf_counter() - t0, 4)

    total_sec = round(time.perf_counter() - t_start, 4)
    timings["total_sec"] = total_sec

    metadata = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "timings_sec": timings,
        "cov_is_pd": cov_diag["cov_is_positive_definite"],
        "sem_df": sem_res["fit_summary"]["df"],
        "sem_converged": sem_res["fit_summary"]["converged"],
        "mc_converged": f"{mc_diag['agreement_rates']['n_converged']}/{mc_diag['agreement_rates']['n_seeds']}",
    }
    save_json(metadata, results_dir / "run_metadata.json")
    logger.info("Pipeline completed in %.2fs | metadata saved to results/run_metadata.json", total_sec)
    return metadata


if __name__ == "__main__":
    run_pipeline()

