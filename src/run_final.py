"""Single-command orchestrator for the Final-Term HIHC empirical & ML/Hybrid pipeline."""

from __future__ import annotations

import platform
import time
from datetime import datetime, timezone
from typing import Any

from src import hihc_ml, hihc_prepare, hihc_report, hihc_sem
from src.utils import ensure_dir, load_config, resolve_path, save_json, setup_logger


def run_final_pipeline(config_path: str | None = None) -> dict[str, Any]:
    """Execute HIHC preparation, SEM baseline, multi-seed CV benchmark, and figure reporting."""
    t_start = time.perf_counter()
    cfg = load_config(config_path)
    out_dir = ensure_dir(resolve_path(cfg, "hihc_results_dir"))
    logger = setup_logger("run_final", out_dir / "run_final_log.txt")

    logger.info("Starting Final-Term HIHC pipeline | config=%s", cfg["_config_path"])
    timings: dict[str, float] = {}

    t0 = time.perf_counter()
    eda = hihc_prepare.run(cfg)
    timings["hihc_prepare_sec"] = round(time.perf_counter() - t0, 4)

    t0 = time.perf_counter()
    sem_fit = hihc_sem.run(cfg)
    timings["hihc_sem_sec"] = round(time.perf_counter() - t0, 4)

    t0 = time.perf_counter()
    hihc_ml.run(cfg)
    timings["hihc_ml_sec"] = round(time.perf_counter() - t0, 4)

    t0 = time.perf_counter()
    report_info = hihc_report.run(cfg)
    timings["hihc_report_sec"] = round(time.perf_counter() - t0, 4)

    timings["total_sec"] = round(time.perf_counter() - t_start, 4)

    metadata = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "timings_sec": timings,
        "sha256_verified": eda["sha256_verified"],
        "n_raw": eda["n_raw"],
        "n_dedup": eda["n_dedup"],
        "sem_dedup_cfi": sem_fit["dedup_178"]["cfi"],
        "sem_dedup_rmsea": sem_fit["dedup_178"]["rmsea"],
        "figures": report_info["figures"],
    }
    save_json(metadata, out_dir / "run_final_metadata.json")
    logger.info("Final-Term HIHC pipeline completed in %.2fs", timings["total_sec"])
    return metadata


if __name__ == "__main__":
    run_final_pipeline()

