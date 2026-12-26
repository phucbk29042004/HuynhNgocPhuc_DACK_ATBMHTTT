"""Step 4 (Final Term): Generate figures and unified Midterm-vs-Final comparison report."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.utils import ensure_dir, load_config, resolve_path, setup_logger


def plot_hihc_corr_heatmap(scores_df: pd.DataFrame, out_path: Path) -> None:
    """Plot correlation heatmap across 5 HIHC constructs and 4 demographic controls."""
    cols = ["ECA", "PCS", "PVI", "PCR", "MBE", "Age", "Gender", "Education", "Employment_type"]
    corr = scores_df[cols].corr()
    vals = corr.to_numpy(dtype=float)

    fig, ax = plt.subplots(figsize=(8.8, 7.2), dpi=200)
    im = ax.imshow(vals, cmap="RdBu_r", vmin=-0.65, vmax=0.65, aspect="auto")
    ax.set_xticks(range(len(cols)))
    ax.set_yticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=35, ha="right", fontsize=9)
    ax.set_yticklabels(cols, fontsize=9)

    for i in range(len(cols)):
        for j in range(len(cols)):
            v = vals[i, j]
            txt_color = "white" if abs(v) >= 0.45 else "black"
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=8, color=txt_color)

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Pearson r", fontsize=9)
    ax.set_title("HIHC Construct & Demographic Correlation Matrix (n=178)", fontsize=11, pad=10)
    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def plot_model_comparison(summary_df: pd.DataFrame, out_path: Path) -> None:
    """Plot side-by-side OOF R2 and RMSE across Baseline, Modern ML, and Hybrid models."""
    sub = summary_df[summary_df["dataset"] == "dedup_178"].copy()
    model_order = [
        "LinearRegression_Baseline",
        "Ridge_Baseline",
        "GradientBoosting",
        "Hybrid_PLS_RF",
        "ExtraTrees",
        "RandomForest",
    ]
    short_labels = {
        "LinearRegression_Baseline": "Linear (Baseline)",
        "Ridge_Baseline": "Ridge (Baseline)",
        "GradientBoosting": "Gradient Boosting",
        "Hybrid_PLS_RF": "Hybrid (PLS+RF)",
        "ExtraTrees": "Extra Trees",
        "RandomForest": "Random Forest",
    }

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 5.2), dpi=200, sharey=True)
    y_pos = np.arange(len(model_order))
    bar_h = 0.36

    for ax, metric, title, xlabel in [
        (axes[0], "oof_r2", "Out-of-Fold R² (Higher is Better)", "OOF R² (3 seeds x 5-fold CV)"),
        (axes[1], "oof_rmse", "Out-of-Fold RMSE (Lower is Better)", "OOF RMSE (3 seeds x 5-fold CV)"),
    ]:
        pcr_vals = [
            float(sub[(sub["target"] == "PCR") & (sub["model"] == m)][metric].iloc[0]) for m in model_order
        ]
        mbe_vals = [
            float(sub[(sub["target"] == "MBE") & (sub["model"] == m)][metric].iloc[0]) for m in model_order
        ]

        b1 = ax.barh(y_pos + bar_h / 2, pcr_vals, height=bar_h, color="#1f77b4", label="Target: PCR (Risk)")
        b2 = ax.barh(y_pos - bar_h / 2, mbe_vals, height=bar_h, color="#2ca02c", label="Target: MBE (Behavior)")

        for bars in (b1, b2):
            for bar in bars:
                w = bar.get_width()
                ax.text(w + 0.006, bar.get_y() + bar.get_height() / 2, f"{w:.3f}", va="center", fontsize=7.5)

        ax.set_yticks(y_pos)
        ax.set_yticklabels([short_labels[m] for m in model_order], fontsize=9)
        ax.set_title(title, fontsize=10.5)
        ax.set_xlabel(xlabel, fontsize=9)
        ax.grid(axis="x", linestyle=":", alpha=0.6)
        ax.set_xlim(0, max(max(pcr_vals), max(mbe_vals)) * 1.18)

    axes[0].legend(loc="lower right", fontsize=8)
    fig.suptitle("Baseline Linear vs Modern Nonlinear & Hybrid Models (HIHC, n=178)", fontsize=12, y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_path)
    plt.close(fig)


def plot_feature_importance(imp_df: pd.DataFrame, out_path: Path) -> None:
    """Plot top 10 permutation importances (RandomForest) for PCR and MBE."""
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), dpi=200)
    for ax, target, color, title in [
        (axes[0], "PCR", "#1f77b4", "Top Drivers of Perceived Risk (PCR)"),
        (axes[1], "MBE", "#2ca02c", "Top Drivers of Mitigation Behavior (MBE)"),
    ]:
        sub = (
            imp_df[(imp_df["target"] == target) & (imp_df["model"] == "RandomForest")]
            .sort_values("importance_mean", ascending=False)
            .head(10)
            .iloc[::-1]
        )
        y_pos = np.arange(len(sub))
        ax.barh(
            y_pos,
            sub["importance_mean"],
            xerr=sub["importance_sd"].fillna(0.0),
            color=color,
            alpha=0.85,
            capsize=3,
        )
        ax.set_yticks(y_pos)
        ax.set_yticklabels(sub["feature"], fontsize=8.5)
        ax.set_xlabel("Permutation Importance (RMSE increase)", fontsize=8.5)
        ax.set_title(title, fontsize=10)
        ax.grid(axis="x", linestyle=":", alpha=0.6)

    fig.suptitle("Permutation Feature Importance Across 5 CV Folds (HIHC, n=178)", fontsize=11.5, y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_path)
    plt.close(fig)


def plot_pred_vs_actual(oof_df: pd.DataFrame, out_path: Path) -> None:
    """Plot Predicted vs Actual scatter comparing Linear Baseline vs Best Modern Model."""
    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.8), dpi=200)
    specs = [
        (axes[0], "PCR", "RandomForest", "Random Forest"),
        (axes[1], "MBE", "ExtraTrees", "Extra Trees"),
    ]
    for ax, target, best_col, best_label in specs:
        yt = oof_df[f"{target}_true"].to_numpy()
        yb = oof_df[f"{target}_pred_LinearRegression_Baseline"].to_numpy()
        ym = oof_df[f"{target}_pred_{best_col}"].to_numpy()

        ax.scatter(yt, yb, alpha=0.45, s=22, color="#d62728", marker="s", label="Linear Baseline")
        ax.scatter(yt, ym, alpha=0.60, s=26, color="#1f77b4", marker="o", label=best_label)
        lo = min(yt.min(), yb.min(), ym.min()) - 0.15
        hi = max(yt.max(), yb.max(), ym.max()) + 0.15
        ax.plot([lo, hi], [lo, hi], "k--", linewidth=1.0, label="Ideal (y = x)")
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        ax.set_xlabel(f"Actual {target} Mean Score", fontsize=9)
        ax.set_ylabel(f"Predicted {target} (Out-of-Fold)", fontsize=9)
        ax.set_title(f"{target}: Linear Baseline vs {best_label}", fontsize=10)
        ax.legend(fontsize=8, loc="upper left")
        ax.grid(linestyle=":", alpha=0.6)

    fig.tight_layout()
    fig.savefig(out_path)
    plt.close(fig)


def write_comparison_markdown(
    eda: dict[str, Any],
    sem_fit: dict[str, Any],
    summary_df: pd.DataFrame,
    paired_df: pd.DataFrame,
    ablation_df: pd.DataFrame,
    out_path: Path,
) -> None:
    """Write structured comparison report mapping Midterm (tyaf029) and Final (HIHC) findings."""
    sub = summary_df[summary_df["dataset"] == "dedup_178"]
    lines = [
        "# So sánh tổng hợp: Giữa kỳ (`tyaf029.pdf`) vs Cuối kỳ (`HIHC.sav`)",
        "",
        "## 1. Khắc phục hạn chế từ bài báo Giữa kỳ (`tyaf029.pdf`)",
        "- **Thiếu dữ liệu thô (`n=263` chỉ có Bảng 3):** Chuyển sang bộ khảo sát người thật `paper 3 data HIHC.sav` (`n_raw=180`, `n_dedup=178`, `0` giá trị thiếu).",
        "- **Chỉ dừng ở cảm nhận rủi ro (`PCR`):** Mở rộng thêm biến mục tiêu hành vi giảm thiểu rủi ro thực tế (`MBE`).",
        f"- **Giới hạn SEM tuyến tính cổ điển:** Khi chạy `semopy` (`MLW`) trên dữ liệu cá nhân `HIHC` (`n=178`), mô hình tuyến tính chỉ đạt `CFI={sem_fit['dedup_178']['cfi']}`, `TLI={sem_fit['dedup_178']['tli']}`, `RMSEA={sem_fit['dedup_178']['rmsea']}` (`chi2={sem_fit['dedup_178']['chi2']}`, `df={sem_fit['dedup_178']['df']}`).",
        "",
        "## 2. Kết quả Benchmark 5-Fold CV x 3 Seeds (`n=178`, Zero Leakage)",
        "",
        "| Mục tiêu | Mô hình | Fold R² (Mean ± SD) | OOF R² | OOF RMSE | OOF MAE | Thời gian/seed (s) |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for _, r in sub.iterrows():
        lines.append(
            f"| {r['target']} | {r['model']} | {r['fold_r2_mean']:.4f} ± {r['fold_r2_sd']:.4f} "
            f"| {r['oof_r2']:.4f} | {r['oof_rmse']:.4f} | {r['oof_mae']:.4f} | {r['mean_seed_cv_sec']:.4f} |"
        )

    lines.extend(
        [
            "",
            "## 3. Kiểm định Paired Bootstrap 95% CI (so với `LinearRegression_Baseline`)",
            "",
            "| Mục tiêu | Mô hình cải tiến | ΔR² | 95% CI (ΔR²) | ΔRMSE | 95% CI (ΔRMSE) | p-value (1-sided) |",
            "|---|---|---:|---|---:|---|---:|",
        ]
    )
    for _, r in paired_df.iterrows():
        lines.append(
            f"| {r['target']} | {r['candidate_model']} | {r['obs_delta_r2']:+.4f} "
            f"| [{r['ci95_delta_r2_low']:+.4f}, {r['ci95_delta_r2_high']:+.4f}] "
            f"| {r['obs_delta_rmse']:+.4f} | [{r['ci95_delta_rmse_low']:+.4f}, {r['ci95_delta_rmse_high']:+.4f}] "
            f"| {r['p_boot_r2_not_better']:.4f} |"
        )

    lines.extend(
        [
            "",
            "## 4. Kết quả Ablation Study (So sánh nhóm đặc trưng)",
            "",
            "| Mục tiêu | Nhóm đặc trưng | Số biến | Mô hình | OOF R² | OOF RMSE |",
            "|---|---|---:|---|---:|---:|",
        ]
    )
    for _, r in ablation_df.iterrows():
        lines.append(
            f"| {r['target']} | {r['feature_set']} | {r['n_features']} | {r['model']} "
            f"| {r['oof_r2']:.4f} | {r['oof_rmse']:.4f} |"
        )

    out_path.write_text("\n".join(lines), encoding="utf-8")


def run(cfg: dict[str, Any] | None = None) -> dict[str, Any]:
    """Generate all HIHC figures and comparison markdown report."""
    if cfg is None:
        cfg = load_config()
    out_dir = ensure_dir(resolve_path(cfg, "hihc_results_dir"))
    fig_dir = ensure_dir(resolve_path(cfg, "figures_dir"))
    logger = setup_logger("hihc_report", out_dir / "hihc_report.log")

    scores_df = pd.read_csv(out_dir / "hihc_construct_scores_178.csv")
    summary_df = pd.read_csv(out_dir / "hihc_model_summary.csv")
    paired_df = pd.read_csv(out_dir / "hihc_paired_tests.csv")
    ablation_df = pd.read_csv(out_dir / "hihc_ablation.csv")
    imp_df = pd.read_csv(out_dir / "hihc_feature_importance.csv")
    oof_df = pd.read_csv(out_dir / "hihc_oof_predictions.csv")

    import json
    eda = json.loads((out_dir / "hihc_eda.json").read_text(encoding="utf-8"))
    sem_fit = json.loads((out_dir / "hihc_sem_fit.json").read_text(encoding="utf-8"))

    fig_paths = {
        "corr_heatmap": fig_dir / "hihc_corr_heatmap.png",
        "model_comparison": fig_dir / "hihc_model_comparison.png",
        "feature_importance": fig_dir / "hihc_feature_importance.png",
        "pred_vs_actual": fig_dir / "hihc_pred_vs_actual.png",
    }

    plot_hihc_corr_heatmap(scores_df, fig_paths["corr_heatmap"])
    plot_model_comparison(summary_df, fig_paths["model_comparison"])
    plot_feature_importance(imp_df, fig_paths["feature_importance"])
    plot_pred_vs_actual(oof_df, fig_paths["pred_vs_actual"])

    md_path = out_dir / "hihc_comparison_map.md"
    write_comparison_markdown(eda, sem_fit, summary_df, paired_df, ablation_df, md_path)

    logger.info("Generated 4 HIHC figures in %s and summary at %s", fig_dir, md_path)
    return {"figures": {k: str(v) for k, v in fig_paths.items()}, "markdown": str(md_path)}


if __name__ == "__main__":
    run()

